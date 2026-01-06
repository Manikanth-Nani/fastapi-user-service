from sqlalchemy.orm import Session
from config.logger import logger
from services.search import hybrid_search
from utils.query_rewrite import rewrite_query
from utils.openai import generate_summarize_stream_response


async def process_user_query(session: Session, user_id: str, user_query: str):
    """
    Executes the user query and generates summarized answer tokens.

    Args:
        session (Session): Active SQLAlchemy session connected to Postgres + pgvector.
        user_id (str): Authenticated user ID.
        user_query (str): Original question asked by the user.

    Yields:
        str: Individual tokens from the LLM response, streamed incrementally over WebSocket.
    """

    logger.info(f"RAG pipeline started | user_id={user_id}")

    # Rewrite query (
    rewritten_query = await rewrite_query(user_query)

    # Hybrid retrieval
    retrieved_context = await hybrid_search(
        session=session,
        user_id=user_id,
        query=rewritten_query
    )

    # Stream answer
    async for token in generate_summarize_stream_response(
        context=retrieved_context,
        query=user_query
    ):
        logger.info(f"getting token by token | token={token}")
        yield token
