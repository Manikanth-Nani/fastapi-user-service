# repositories/user_repository.py

from beanie import PydanticObjectId
from pydantic import EmailStr

from model.user import User
from config.logger import get_logger

logger = get_logger(__name__)


class UserRepository:
    """
    Repository layer responsible for all database operations related to User.
    This layer contains ONLY DB interactions, no business logic.
    """


    @staticmethod
    async def get_by_username(username: str) -> User | None:
        """
        Fetch a user document using username.

        Args:
            username (str): Username of the user.

        Returns:
            User | None: User document if found, otherwise None.
        """
        logger.info(f"Searching user by username={username}")
        return await User.find_one(User.username == username)


    @staticmethod
    async def get_by_email(email: EmailStr) -> User | None:
        """
        Fetch a user document using email.

        Args:
            email (str): Email of the user.

        Returns:
            User | None: User document if exists.
        """
        logger.info(f"Searching user by email={email}")
        return await User.find_one(User.email == email)


    @staticmethod
    async def get_by_id(user_id: str | PydanticObjectId) -> User | None:
        """
        Fetch a user document using its ID.

        Args:
            user_id (str | ObjectId): ID of the user.

        Returns:
            User | None: User document.
        """
        logger.debug(f"Fetching user by ID={user_id}")
        return await User.get(user_id)


    @staticmethod
    async def create(user: User) -> User:
        """
        Insert a new user in the database.

        Args:
            user (User): User document.

        Returns:
            User: Inserted user document.
        """
        logger.info(f"Creating new user: {user.username}")
        await user.insert()
        return user


    @staticmethod
    async def update(user: User) -> User:
        """
        Update an existing user in the database.

        Args:
            user (User): User document with updated fields.

        Returns:
            User: Updated user document.
        """
        logger.info(f"Updating user: {user.username}")
        await user.save()
        return user


    @staticmethod
    async def username_exists(username: str) -> bool:
        """
        Check whether a username already exists.

        Args:
            username (str): Username string.

        Returns:
            bool: True if exists, False otherwise.
        """
        exists = await User.find_one(User.username == username) is not None
        logger.debug(f"Username exists={exists} for username={username}")
        return exists


    @staticmethod
    async def email_exists(email: str) -> bool:
        """
        Check whether an email already exists.

        Args:
            email (str): Email string.

        Returns:
            bool: True if exists, False otherwise.
        """
        exists = await User.find_one(User.email == email) is not None
        logger.debug(f"Email exists={exists} for email={email}")
        return exists


    @staticmethod
    async def set_email_confirmed(email: EmailStr):
        """
        Mark a user's email as confirmed.

        Args:
            email (str): User's email.

        Returns:
            User | None: Updated user or None if not found.
        """
        logger.info(f"Setting email confirmed for {email}")
        user = await User.find_one(User.email == email)
        if not user:
            logger.warning(f"User not found for email={email}")
            return None

        user.email_confirmed = True
        await user.save()
        return user

    @staticmethod
    async def set_password(user: User, new_password: str):
        logger.info(f"Setting new password for user: {user.username}")
        user.hashed_password = new_password
        await user.save()
        return user
