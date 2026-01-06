import asyncio
from typing import List

from fastapi import HTTPException, status
from sqlalchemy import insert
from sqlalchemy.orm import sessionmaker

from config.vector_db import engine
from model.document import Document
from utils.document_utils import load_document, chunk_the_data, clean_text
from utils.openai import generate_embeddings
from config.logger import logger

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

async def get_all_embeddings(chunks) -> List[List[float]]:
    """
    Parallelize OpenAI calls with timeout protection.
    """
    tasks = [
        generate_embeddings(chunk.page_content)
        for chunk in chunks
    ]

    try:
        results = await asyncio.wait_for(asyncio.gather(*tasks), timeout=60.0)
        return results
    except asyncio.TimeoutError:
        logger.error("OpenAI embedding generation timed out.")
        raise Exception("OpenAI API timed out during embedding generation.")
    except Exception as e:
        logger.error(f"Error generating embeddings: {e}")
        raise

async def _process_and_store_document(file_path: str, file_name: str, user_id: str, session):
    """
    This function will chunk the document , created embeddings and store to vector db.

    Args:
        file_path (str): Document path.
        file_name(str): Document name.
        user_id(str): Authenticated User id.
        session: Instance of vector db session.
    """

    try:
        logger.info(f"processing file: {file_path}")
        documents = load_document(file_path)

        # Clean the text in the documents
        for document in documents:
            document.page_content = clean_text(document.page_content)

        # Chunk the document
        chunked_documents = chunk_the_data(documents)
        logger.info(f"Generated {len(chunked_documents)} chunks.")

        # Create embeddings of document
        embeddings = await get_all_embeddings(chunked_documents)
        logger.info("Generated embeddings.")

        if len(chunked_documents) != len(embeddings):
            raise ValueError(
                f"Mismatch: {len(chunked_documents)} chunks vs {len(embeddings)} embeddings. Data lost."
            )

        document_data_to_insert = [
            {
                "user_id": user_id,
                "file_name": file_name,
                "content":content.page_content,
                "embedding": embedding
            }
            for content, embedding in zip(chunked_documents, embeddings)
        ]
        session.execute(insert(Document), document_data_to_insert)
        session.commit()

        logger.info(f"Successfully stored {len(document_data_to_insert)} chunks in vector db.")
    except Exception as e:
        session.rollback()
        logger.error(f"Failed to ingest document {file_name}: {str(e)}")
        raise HTTPException(
            detail={"error": f"unable to ingest the document: {str(e)}"},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

def process_and_store_document(
    file_path: str,
    file_name: str,
    user_id: str,
):
    """
    Sync wrapper for Celery tasks.
    """
    session = SessionLocal()
    try:
        asyncio.run(
            _process_and_store_document(
                file_path=file_path,
                file_name=file_name,
                user_id=user_id,
                session=session,
            )
        )
    finally:
        session.close()