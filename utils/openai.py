import os
from typing import Generator, AsyncGenerator

from fastapi import HTTPException, status
from openai import OpenAI, AsyncOpenAI

from config.logger import logger
from config.settings import settings
from utils.prompts import RAG_SYSTEM_PROMPT, RAG_USER_PROMPT

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)


async def generate_embeddings(text):
    """
    Generates the embeddings of the text.

    Args:
        text (str): Text to generate embeddings for.

    Returns:
        list: Text representation in vector form.
    """
    try:
        response = await client.embeddings.create(
            input=text,
            model=settings.OPENAI_EMBEDDING_MODEL
        )
        embedding = response.data[0].embedding
        logger.info(f"Generated embeddings successfully")
        return embedding
    except Exception as e:
        logger.errror(f"Embedding failed: {str(e)}")
        raise HTTPException(
            detail={"error": f"Embedding failed"},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


async def chat_completion(prompt: str) -> str:
    """
    Executes a single-turn chat completion call to the LLM.

    WHY:
    - Used for lightweight tasks like query rewriting
    - Keeps OpenAI SDK usage centralized

    Args:
        prompt (str): Prompt to send to the LLM

    Returns:
        str: Model-generated text response

    Raises:
        HTTPException: If OpenAI request fails
    """
    try:
        completion = await client.chat.completions.create(
            model=settings.OPENAI_LLM_MODEL,
            messages=[
                {"role": "system", "content": "You are a helpful AI assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=150
        )
        return completion.choices[0].message.content

    except Exception as e:
        logger.error(f"Chat completion failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chat completion failed: {str(e)}"
        )



async def generate_summarize_stream_response(context: str, query: str) -> AsyncGenerator[str, None]:
    """
    Streams LLM response token-by-token using OpenAI streaming.

    Args:
        context (str): Retrieved document text
        query (str): User query

    Yields:
        str: Generated token
    """
    logger.info("Generating summarized stream response")

    formatted_user_prompt = RAG_USER_PROMPT.format(
        document_text=context,
        question=query
    )

    messages = [
        {"role": "system", "content": RAG_SYSTEM_PROMPT},
        {"role": "user", "content": formatted_user_prompt}
    ]

    try:
        response = await client.chat.completions.create(
            model=settings.OPENAI_LLM_MODEL,
            messages=messages,
            temperature=settings.OPENAI_TEMPERATURE,
            stream=True,
        )

        async for chunk in response:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    except Exception as e:
        logger.error(f"Streaming error: {str(e)}")
        yield "An error occurred while generating the response."