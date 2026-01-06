import re

from fastapi import HTTPException, status
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter

from config.settings import settings


def load_document(file_path):
    """
    Loads a document from the file path.

    Args:
        file_path (str): Path to the document file.

    Returns:
        list: A list of documents loaded from the file.
    """
    try:
        if file_path.endswith(".pdf"):
            loader = PyPDFLoader(file_path)
        else:
            raise HTTPException(
                detail={"error": "Unsupported file format"},
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE
            )

        documents = loader.load()
        return documents
    except Exception as e:
        raise HTTPException(
            detail={"error": f"unable to load the document: {str(e)}"},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


def chunk_the_data(documents):
    """
    Splits the documents into smaller chunks.

    Args:
        documents (list): A list of documents to be split.

    Returns:
        list: list of chunked documents.
    """
    try:
        text_splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
            model_name=settings.OPENAI_LLM_MODEL,chunk_size=settings.TEXT_CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP
        )
        chunked_documents = text_splitter.split_documents(documents)
        return chunked_documents
    except Exception as e:
        raise HTTPException(
            detail={"error": f"Unable to chunk the data: {str(e)}"},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


def clean_text(uncleaned_text: str) -> str:
    """
    Clean the provided text by removing special characters, reducing repeated punctuation,
    and whitespace.

    Args:
        uncleaned_text (str): The text to be cleaned.

    Returns:
        str: The cleaned text.
    """
    try:
        # Remove special characters
        special_chars = r'[^A-Za-z0-9\s\.,;:\'\"\?\!\-]'
        text = re.sub(special_chars, '', uncleaned_text)

        # Reduce repeated punctuation
        pattern = r'(\.|!|,|;|:|\?){2,}'
        text = re.sub(pattern, lambda m: m.group(1), text)

        # Reduce whitespace
        text = re.sub(r'\n\s*\n', '\n\n', text)
        text = re.sub(r'\s+', ' ', text)

        return text.strip()
    except Exception as e:
        return uncleaned_text
