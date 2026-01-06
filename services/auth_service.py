from typing import Any

from fastapi import HTTPException
from passlib.context import CryptContext
from pydantic import EmailStr
from starlette import status

from celery_tasks.task import send_email
from config.logger import get_logger
from config.redis_client import redis
from config.settings import settings
from model.user import User
from repositories.user_repository import UserRepository
from utils.jwt import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
)
from utils.verification_token import generate_verification_token, decode_verification_token

logger = get_logger(__name__)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    """
    Service layer containing all business logic for authentication.
    This layer does NOT talk directly to the DB — it uses repositories.
    """

    @staticmethod
    async def register_user(username: str, email: EmailStr, full_name: str, password: str) -> tuple[User, Any]:
        """
        Register a new user and send verification email.

        Args:
            username (str): New username.
            email (str): User email.
            full_name (str): Full name of the user.
            password (str): Raw password.

        Returns:
            User: Newly created user document.
        """
        logger.info(f"Registering new user: username={username}, email={email}")
        if await UserRepository.get_by_username(username) is not None:
            logger.warning("Username already exists")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")

        if await UserRepository.get_by_email(email) is not None:
            logger.warning("Email already exists")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")

        hashed = pwd_context.hash(password)

        user = User(
            username=username,
            email=email,
            full_name=full_name,
            hashed_password=hashed,
            email_confirmed=False,
        )

        user = await UserRepository.create(user)

        # send verification email
        token = generate_verification_token(email)
        task = send_email.apply_async(args=[email, token], retry=False)
        logger.info(f"Verification email sent to {email}")

        logger.info(f"Successfully registered user: username={username}, email={email}")
        return user, task.id

    @staticmethod
    async def login_user(username: str, password: str):
        """
        Authenticate user and generate JWT access + refresh tokens.

        Args:
            username (str): Username.
            password (str): User password.

        Returns:
            tuple(access_token, refresh_token)
        """
        logger.info(f"User login attempt: username={username}")

        user = await UserRepository.get_by_username(username)

        if not user or not pwd_context.verify(password, user.hashed_password):
            logger.warning("Invalid login credentials")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail= "Invalid username or password")

        if not user.email_confirmed:
            logger.warning("Email not verified for user")
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail= "Email not verified")

        access = create_access_token(user.username, str(user.id))
        refresh = create_refresh_token(user.username, str(user.id))
        logger.info(f"Created access and refresh token for username={username}")

        await redis.set(
            f"refresh:{user.id}",
            refresh,
            ex=settings.REFRESH_TOKEN_EXPIRE_MINUTES * 60
        )

        logger.info(f"User logged in successfully: {username}")
        return access, refresh


    @staticmethod
    async def refresh_tokens(refresh_token: str):
        """
        Refresh the access + refresh token pair.

        Args:
            refresh_token (str): JWT refresh token.

        Returns:
            tuple(new_access_token, new_refresh_token)
        """
        logger.debug("Refreshing tokens...")

        payload = decode_refresh_token(refresh_token)
        if not payload:
            logger.warning("Invalid refresh token")
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail= "Invalid refresh token")

        user_id = payload["id"]
        stored = await redis.get(f"refresh:{user_id}")

        if stored != refresh_token:
            logger.warning("Refresh token expired or mismatched")
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail= "Refresh token expired")

        new_access = create_access_token(payload["sub"], user_id)
        new_refresh = create_refresh_token(payload["sub"], user_id)

        await redis.set(f"refresh:{user_id}", new_refresh, ex=settings.REFRESH_TOKEN_EXPIRE_MINUTES * 60)

        logger.info("Tokens refreshed successfully")
        return new_access, new_refresh

    @staticmethod
    async def logout_user(token: str):
        """
        Logout user by blacklisting the access token.

        Args:
            token (str): JWT access token.

        Returns:
            bool: True on success.
        """
        logger.info("Logging out user...")

        await redis.set(f"blacklist:{token}", "1")

        return True


    @staticmethod
    async def verify_user_account(token: str):
        email = decode_verification_token(token)
        if not email:
            logger.warning("verification token expired")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="verification token expired")

        await UserRepository.set_email_confirmed(email)
        return True
