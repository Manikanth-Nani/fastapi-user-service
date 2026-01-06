from typing import Annotated

from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer
from pydantic import EmailStr

from config.logger import logger
from schemas.users import PasswordChangeRequest, UserResponseSchema
from services.user_service import UserService

router = APIRouter()
oauth2_bearer = OAuth2PasswordBearer(tokenUrl="/auth/login")

@router.get("/me",
            response_model=UserResponseSchema,
            status_code=status.HTTP_200_OK,
            summary="Current authenticated user's details",
            description="This endpoint Gets the current authenticated user's details."
            )
async def get_user_me(token: Annotated[str, Depends(oauth2_bearer)], user_service: UserService = Depends()):
    """
    Get the current authenticated user's details.

    Args:
        token (Annotated[str, Depends(oauth2_bearer)]): current authenticated user.
        user_service: Injected user service

    Returns:
        UserResponseSchema: The current authenticated user's details.
    """
    logger.info("[USER ROUTER] current authenticated user")
    try:
        user = await user_service.get_current_active_user(token)
        user_response_schema = UserResponseSchema(
            username=user.username,
            email=user.email,
            full_name=user.full_name
        )
        return user_response_schema

    except Exception as e:
        logger.info("[USER ROUTER] failed when getting current authenticated user")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/{user_email}",
            summary="User details",
            response_model=UserResponseSchema,
            status_code=status.HTTP_200_OK,
            description="This endpoint Get the details of a user by their email."
            )
async def get_user_details(user_email: EmailStr, user_service: UserService = Depends()):
    """
    Get the details of a user by their email.

    Args:
        user_email (EmailStr): The email of the user.
        user_service: Injected user service

    Returns:
        UserResponseSchema: The details of the user.
    """
    logger.info("[USER ROUTER] Get user Details")

    user = await user_service.get_user_details(user_email)
    user_response_schema = UserResponseSchema(
        username=user.username,
        email=user.email,
        full_name=user.full_name
    )
    return user_response_schema



@router.put("/change_password",
            status_code=status.HTTP_200_OK,
            summary="Updates the user password",
            description="This endpoint Updates the current authenticate user password"
            )
async def change_password(token: Annotated[str, Depends(oauth2_bearer)],
                          passwords: PasswordChangeRequest, user_service: UserService = Depends()):
    """
    Updates the current authenticate user password.

    Args:
        token (Annotated[str, Depends(oauth2_bearer)]): current authenticated user.
        user_service: Injected user service
        passwords(PasswordChangeRequest): The current authenticated user current and new passwords.

    Returns:
        str: A success message.
    """
    logger.info("[USER ROUTER] change current authenticated user password")
    user = await user_service.change_password(token,passwords.current_password, passwords.new_password)

    return JSONResponse(
        content={"success": "password changed successfully"},
        status_code=status.HTTP_200_OK
    )
