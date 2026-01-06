from fastapi import WebSocket, WebSocketException, status, WebSocketDisconnect

from repositories.user_repository import UserRepository
from utils.jwt import decode_access_token
from config.logger import get_logger

logger = get_logger(__name__)


async def get_current_user_ws(websocket: WebSocket):
    """
    Authenticate a WebSocket connection using JWT passed as query param.

    Expected:
        ws://host/rag/query?token=<JWT>

    Args:
        websocket (WebSocket): Incoming WebSocket connection.

    Returns:
        User: Authenticated user object.

    Raises:
        WebSocketException: If authentication fails.
    """
    token = websocket.query_params.get("token")

    if not token:
        logger.warning("WebSocket rejected: Missing token")
        await websocket.close(
            code=status.WS_1008_POLICY_VIOLATION,
            reason="Missing authentication token"
        )
        raise WebSocketDisconnect()

    payload = decode_access_token(token)
    if not payload:
        logger.warning("WebSocket rejected: Invalid token")
        await websocket.close(
            code=status.WS_1008_POLICY_VIOLATION,
            reason="Invalid or expired token"
        )
        raise WebSocketDisconnect()

    user_id = payload.get("id")
    user = await UserRepository.get_by_id(user_id)

    if not user:
        logger.warning("WebSocket rejected: User not found")
        await websocket.close(
            code=status.WS_1008_POLICY_VIOLATION,
            reason="User not found"
        )
        raise WebSocketDisconnect()

    logger.info(f"WebSocket authenticated for user={user.username}")
    return user


