from sqlalchemy.orm import Session
from sqlalchemy.sql import select
from sqlalchemy.sql import text

from config.logger import logger
from model.document import Document
from utils.openai import generate_embeddings


def vector_search(session: Session, user_id: str, query_embedding, k: int = 5):
    """
    Semantic search scoped to a user.
    Args:
        session (Session): The database session.
        query_embedding: The embedding of the query.
        k (int): The number of top similar documents to retrieve.
        user_id(str): The user's id.

    Returns:
        str: The combine text of the top similar documents.
    """

    relevant_docs_stmt = (
        select(Document).
        where(Document.user_id == user_id).
        order_by(Document.embedding.cosine_distance(query_embedding)).
        limit(k)
    )

    result = session.execute(relevant_docs_stmt).scalars().all()
    return result


def bm25_search(session: Session, user_id: str, query: str, k: int = 5):
    """
    High-performance Lexical search using the persisted search_vector index.
    """
    sql = text("""
        SELECT *
        FROM document_embeddings
        WHERE user_id = :user_id
        AND search_vector @@ websearch_to_tsquery('english', :query)
        ORDER BY ts_rank_cd(search_vector, websearch_to_tsquery('english', :query)) DESC
        LIMIT :k
    """)

    # Use from_statement to map the SQL results back to Document objects
    stmt = select(Document).from_statement(sql).params(
        query=query,
        user_id=user_id,
        k=k
    )

    return session.scalars(stmt).all()


async def hybrid_search(session: Session, user_id: str, query: str, k: int = 5) -> str:
    """
    Hybrid search (BM25 + pgvector) scoped per user.
    """
    query_embedding = await generate_embeddings(query)
    logger.info("successfully generated query embeddings")

    vector_docs = vector_search(session, user_id, query_embedding, k)
    logger.info("successfully completed vector search")

    bm25_docs = bm25_search(session, user_id, query, k)
    logger.info("successfully completed elastic search")

    seen_ids = set()
    results = []
    logger.info(f"vector documents:{vector_docs[0]}")
    logger.info(f"bm25 documents:{bm25_docs} , {type(bm25_docs)}")
    for doc in vector_docs:
        if doc.id not in seen_ids:
            results.append(doc.content)
            seen_ids.add(doc.id)

    for row in bm25_docs:
        if row.id not in seen_ids:
            results.append(row.content)
            seen_ids.add(row.id)

    logger.info("successfully completed hybrid search")
    return "\n".join(results)

