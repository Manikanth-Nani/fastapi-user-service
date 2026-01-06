from datetime import datetime, timezone, timedelta

from jose import jwt
from jose.exceptions import ExpiredSignatureError, JWTError

from config.logger import logger
from config.settings import settings

ALGORITHM = "HS256"

def _create_token(username: str, user_id: str, expire_minutes: int, token_type: str) -> str:
    """
        Internal function for generating both access and refresh tokens.

    Args:
        username (str): The username of the user.
        user_id (str): The unique ID of the user.
        expire_minutes (int): Token expire time.
        token_type (str): Token type.

    Returns:
        str: The encoded JWT token.
    """
    expire = datetime.now(timezone.utc) + timedelta(
        minutes = expire_minutes
    )
    payload = {
        "sub": username,
        "id": user_id,
        "type": token_type,
        "exp": expire
    }

    return jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)

def create_access_token(username: str, user_id: str):
    """
    Create a short-lived access token.
    """
    return _create_token(username, user_id, settings.ACCESS_TOKEN_EXPIRE_MINUTES, token_type="access")

def create_refresh_token(username: str, user_id: str):
    """
    Create a long-lived refresh token
    """
    return _create_token(username, user_id, settings.REFRESH_TOKEN_EXPIRE_MINUTES, token_type="refresh")


def decode_token(token: str):
    """
    Decode the provided JWT token.

    Args:
        token (str): The JWT token to decode.

    Returns:
        dict: The decoded token payload.
    """
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
    except ExpiredSignatureError:
        logger.warning("Token expired")
    except JWTError:
        logger.warning("Invalid token")
    return None


def decode_access_token(token: str):
    """
     Decode the provided JWT access token.
    """
    payload = decode_token(token)
    if payload and payload.get("type") == "access":
        return payload
    return None



def decode_refresh_token(token: str):
    """
        Decode the provided JWT refresh token.
    """
    payload = decode_token(token)
    if payload and payload.get("type") == "refresh":
        return payload
    return None