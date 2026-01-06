from utils.openai import chat_completion
from config.logger import logger


async def rewrite_query(original_query: str) -> str:
    """
    Rewrite user query to improve retrieval quality.

    Args:
        original_query (str): Raw user question

    Returns:
        str: Rewritten query
    """
    prompt = f"""
    Rewrite the following user query to be more explicit and detailed
    for document retrieval. Do NOT answer the question.

    Query: {original_query}
    """

    try:
        rewritten = await chat_completion(prompt)
        logger.info(f"Query rewritten successfully: {original_query}")
        return rewritten.strip()

    except Exception as e:
        logger.warning(f"Query rewrite failed, using original query: {e}")
        return original_query
