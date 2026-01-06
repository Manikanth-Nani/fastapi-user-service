from fastapi import HTTPException, status
from passlib.context import CryptContext
from pydantic import EmailStr

from config.logger import logger
from config.redis_client import redis
from model.user import User
from repositories.user_repository import UserRepository
from utils.jwt import decode_access_token

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class UserService:


    @staticmethod
    async def get_current_active_user(token: str) -> User:
        """
        Fetch the authenticated user's information.

        Args:
            token (str): JWT access token.

        Returns:
            User: User document.
        """
        logger.debug("Fetching current user...")

        # blocked?
        if await redis.get(f"blacklist:{token}"):
            logger.warning("Token is blacklisted")
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token is blacklisted")

        payload = decode_access_token(token)
        if not payload:
            logger.warning("Invalid access token")
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid access token")

        user = await UserRepository.get_by_id(payload["id"])
        if not user:
            logger.error("User not found after decoding token")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        return user

    @staticmethod
    async def get_user_details(user_email: EmailStr):
        """
        Get the details of a user by their email.

        Args:
            user_email (EmailStr): The email of the user.

        Returns:
            User: The details of the user.

        """
        user = await UserRepository.get_by_email(user_email)

        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        return  user

    @staticmethod
    async def change_password(token: str, current_password: str, new_password: str):
        """
        Updates the current authenticate user password.

        Args:
            token (str): The current authenticated user token.
            current_password(str): The current authenticated user current password.
            new_password(str): The current authenticated user new password.

        Returns:
            str: A success message.
        """
        user = await UserService.get_current_active_user(token)

        if current_password == new_password:
            raise HTTPException(
                detail={"error": "new password same as current password."},
                status_code=status.HTTP_401_UNAUTHORIZED
            )

        if not pwd_context.verify(current_password, user.hashed_password):
            raise HTTPException(
                detail={"error": "current password doesn't match"},
                status_code=status.HTTP_401_UNAUTHORIZED
            )

        new_hashed_password = pwd_context.hash(new_password)
        await UserRepository.set_password(user, new_hashed_password)

        return user