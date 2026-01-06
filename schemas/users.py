from pydantic import BaseModel, EmailStr


class UserRequestSchema(BaseModel):
    """
    Schema for creating a new user.

    Attributes:
        username (str): The username of the user.
        email (EmailStr): The email address of the user.
        full_name (str): The full name of the user.
        password (str): The password of the user.
    """

    username: str
    email: EmailStr
    full_name: str
    password: str

    class Config:
        orm_mode = True
        json_schema_extra = {
            "example": {
                "username": "john12",
                "email": "john@org.com",
                "full_name": "John Doe",
                "password": "john1234"
            }
        }


class UserResponseSchemaWithTaskID(BaseModel):
    """
    Schema for returning user details in the response.

    Attributes:
        username (str): The username of the user.
        email (EmailStr): The email address of the user.
        full_name (str): The full name of the user.
        task_id (str): The id of email sending background task.
    """

    username: str
    email: EmailStr
    full_name: str
    task_id: str

    class Config:
        json_schema_extra = {
            "example": {
                "username": "john12",
                "email": "john@org.com",
                "full_name": "John Doe"
            }
        }


class UserResponseSchema(BaseModel):
    """
    Schema for returning user details in the response.

    Attributes:
        username (str): The username of the user.
        email (EmailStr): The email address of the user.
        full_name (str): The full name of the user.
    """

    username: str
    email: EmailStr
    full_name: str

    class Config:
        json_schema_extra = {
            "example": {
                "username": "john12",
                "email": "john@org.com",
                "full_name": "John Doe"
            }
        }


class TokenResponseSchema(BaseModel):
    """
    Schema for returning the JWT token in the response.

    Attributes:
        access_token (str): The JWT token.
        refresh_token (str): The JWT token.
        token_type (str): The type of the token.
    """

    access_token: str
    refresh_token: str
    token_type: str = "bearer"

    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGc..",
                "refresh_token":"eyJhbGc...",
                "token_type": "bearer"
            }
        }

class RefreshTokenSchema(BaseModel):
    """
        Schema for  the JWT token in the response.

        Attributes:
            refresh_token (str): The JWT token.
        """
    refresh_token: str


class PasswordChangeRequest(BaseModel):
    """
    Schema for updating user current password.

    Attributes:
        current_password (str): user current password.
        new_password (str): user new password.
    """

    current_password: str
    new_password: str

    class Config:
        json_schema_extra = {
            "example": {
                "current_password": "john1..",
                "new_password": "john23.."
            }
        }

class SuccessMessageSchema(BaseModel):
    """
    Schema for logout user.

    Attributes:
        success (str): logout success.
    """

    success: str
