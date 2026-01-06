from enum import Enum
from typing import Annotated, Optional

from beanie import Document, Indexed
from pydantic import field_validator, EmailStr

from model.base import AuditBase


class UserRole(str, Enum):
    ADMIN = "Admin"
    User = "User"


class User(AuditBase, Document):
    """
    User model representing a user in the database.

    Attributes:
        username (str): The username of the user.
        email (EmailStr): The email address of the user.
        full_name (str): The full name of the user.
        hashed_password (str): The hashed password of the user.
        email_confirmed (bool): Indicates whether the user email is confirmed or not.
    """
    username: Annotated[str, Indexed(unique=True)]
    email: Annotated[EmailStr, Indexed(unique=True)]
    full_name: Optional[str] = None
    hashed_password: str
    email_confirmed: bool = False
    role: UserRole = UserRole.User

    class Settings:
        name = "user"

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, v):
        return v.lower()

    class Config:
        json_schema_extra = {
            "example": {
                "username": "john12",
                "email": "john@org.com",
                "full_name": "John Doe",
                "password": "john1234",
                "email_confirmed": False,
                "role": "Admin"
            }
        }
