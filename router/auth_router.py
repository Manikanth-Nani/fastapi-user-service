from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from typing import Annotated
from starlette.responses import JSONResponse

from config.logger import logger
from schemas.users import UserRequestSchema, UserResponseSchemaWithTaskID, TokenResponseSchema, RefreshTokenSchema, \
    SuccessMessageSchema
from services.auth_service import AuthService

oauth2_bearer = OAuth2PasswordBearer(tokenUrl="/auth/login")
router = APIRouter()


@router.post("/signup", response_model=UserResponseSchemaWithTaskID, status_code=status.HTTP_201_CREATED,
             summary="Create a new user", description="This endpoint creates a new user in the database."
             )
async def register_user(payload: UserRequestSchema, auth_service: AuthService = Depends()):
    """
    Register a new user.

    Args:
        payload (UserRegisterSchema): User registration details such as username, email, and password.
        auth_service (AuthService): Injected authentication service.

    Returns:
        UserResponseSchemaWithTaskID: user details.

    Raises:
        HTTPException: If the user already exists or registration fails.
    """
    logger.info(f"[AUTH ROUTER] Register endpoint called for email: {payload.email}")

    try:
        result, email_task_id = await auth_service.register_user(
            payload.username, payload.email,payload.full_name, payload.password)

        user_response_schema = UserResponseSchemaWithTaskID(
            username=result.username,
            email=result.email,
            full_name=result.full_name,
            task_id=email_task_id

        )

        logger.info(f"[AUTH ROUTER] User registered successfully: {payload.email}")
        return user_response_schema

    except Exception as e:
        logger.error(f"[AUTH ROUTER] Registration failed: {e}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/login", response_model=TokenResponseSchema, status_code=status.HTTP_200_OK,
             summary="Authenticate a user", description="This endpoint authenticates a user and returns a JWT tokens."
             )
async def login(form_data: OAuth2PasswordRequestForm = Depends(), auth_service: AuthService = Depends()):
    """
    Authenticate a user and generate JWT tokens.

    Args:
        form_data (OAuth2PasswordRequestForm): Form containing username & password.
        auth_service (AuthService): Injected authentication service.

    Returns:
        TokenResponseSchema: Contains access token, refresh token, and token type.

    Raises:
        HTTPException: If credentials are invalid.
    """
    logger.info(f"[AUTH ROUTER] Login attempt for: {form_data.username}")

    try:
        access_token, refresh_token = await auth_service.login_user(form_data.username, form_data.password)
        token_response_schema = TokenResponseSchema(
            access_token=access_token,
            refresh_token=refresh_token
        )
        logger.info(f"[AUTH ROUTER] Login successful: {form_data.username}")
        return token_response_schema

    except Exception as e:
        logger.error(f"[AUTH ROUTER] Login failed: {e}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))


@router.post("/refresh", response_model=TokenResponseSchema,  status_code=status.HTTP_201_CREATED,
             summary="Generate a new access token using the refresh token.", description="This endpoint creates a new access token using the refresh token.")
async def refresh_token(payload: RefreshTokenSchema, auth_service: AuthService = Depends()):
    """
    Generate a new access token using the refresh token.

    Args:
        payload (RefreshTokenSchema): Contains refresh token string.
        auth_service (AuthService): Injected authentication service.

    Returns:
        TokenResponseSchema: New access token and refresh token.

    Raises:
        HTTPException: If refresh token is invalid or expired.
    """
    logger.info("[AUTH ROUTER] Refresh token endpoint called")

    try:
        new_access_token, new_refresh_token = await auth_service.refresh_tokens(payload.refresh_token)
        token_response_schema = TokenResponseSchema(
            access_token=new_access_token,
            refresh_token=new_refresh_token
        )
        logger.info("[AUTH ROUTER] Token refreshed successfully")
        return token_response_schema

    except Exception as e:
        logger.error(f"[AUTH ROUTER] Refresh token failed: {e}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))


@router.post("/logout", response_model=SuccessMessageSchema ,status_code=status.HTTP_200_OK, summary="Logout a user",
             description="This endpoint logs out a user by blacklisting the JWT token.")
async def logout_user(token: Annotated[str, Depends(oauth2_bearer)], auth_service: AuthService = Depends()):
    """
    Logout user by blacklisting the refresh token.

    Args:
        token (Annotated[str, Depends(oauth2_bearer)]): current authenticated user.
        auth_service (AuthService): Injected authentication service.

    Returns:
        dict: Confirmation message.
    """
    logger.info("[AUTH ROUTER] Logout endpoint called")

    try:
        await auth_service.logout_user(token)
        success_response_schema = SuccessMessageSchema(
            success="successfully logged out"
        )
        logger.info("[AUTH ROUTER] User logged out successfully")
        return success_response_schema

    except Exception as e:
        logger.error(f"[AUTH ROUTER] Logout failed: {e}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.get("/verify/{token}", response_model=SuccessMessageSchema ,status_code=status.HTTP_200_OK, summary="verify user email",
             description="This endpoint verified the user's email using provided verification token.")
async def verify_user_account(token: str, auth_service: AuthService = Depends()):
    """
    Logout user by blacklisting the refresh token.

    Args:
        token (Annotated[str, Depends(oauth2_bearer)]): current authenticated user.
        auth_service (AuthService): Injected authentication service.

    Returns:
        dict: Confirmation message.
    """
    logger.info("[AUTH ROUTER] verify email endpoint called")

    try:
        await auth_service.verify_user_account(token)
        success_response_schema = SuccessMessageSchema(
            success="Email verified successfully"
        )
        logger.info("[AUTH ROUTER] Email verified successfully")
        return success_response_schema

    except Exception as e:
        logger.error(f"[AUTH ROUTER] Email verification failed: {e}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))