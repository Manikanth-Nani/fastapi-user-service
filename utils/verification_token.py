from fastapi import status, HTTPException
from itsdangerous import URLSafeTimedSerializer
from pydantic import EmailStr, TypeAdapter
from starlette.responses import JSONResponse

from config.logger import logger
from config.settings import settings

email_adapter = TypeAdapter(EmailStr)

def generate_verification_token(user_email: EmailStr):
    """
    Creates a token.

    Args:
        user_email (str): The email of the user.

    Returns:
        str: The encoded token.
    """

    try:
        serializer = URLSafeTimedSerializer(secret_key=settings.SECRET_KEY)
        verification_token = serializer.dumps(user_email, salt="activate")
        return verification_token

    except Exception as e:
        logger.warning(f"unable to create verification token : {e}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="unable to create verification token")


def decode_verification_token(token: str, expiration=3600) -> EmailStr:
    """
    Decode the provided  token.

    Args:
        token (str): The token to decode.
        expiration(int): token expire time
    Returns:
        str: User email from the decoded token.
    """
    logger.info(f"decode verification token: {token}")
    serializer = URLSafeTimedSerializer(secret_key=settings.SECRET_KEY)
    try:
        email = serializer.loads(
            token,
            salt="activate",
            max_age=expiration
        )
        return email_adapter.validate_python(email)
    except Exception as e:
        logger.warning(f"email verification token expired: {e}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="email verification token expired")
