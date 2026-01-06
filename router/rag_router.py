import os

from fastapi import APIRouter, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.params import Depends
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import sessionmaker
from typing import Annotated
from starlette import status

from celery_tasks.task import ingest_document
from config.logger import logger
from config.vector_db import engine
from services.rag_service import process_user_query
from services.user_service import UserService
from services.websocket_auth import get_current_user_ws
from utils.websocket import ConnectionManager

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

router = APIRouter()
websocket_manager = ConnectionManager()
oauth2_bearer = OAuth2PasswordBearer(tokenUrl="/auth/login")

@router.post("/upload",
             summary="Ingest document into Vector DB",
             description="This endpoint Generates the document embeddings and stores them into a Vector Database"
             )
async def upload_file( token: Annotated[str, Depends(oauth2_bearer)],file: UploadFile = File(...), user_service: UserService = Depends()):
    """
    Generates the document embeddings and stores them into a Vector Database.

    Args:
        token (Annotated[str, Depends(oauth2_bearer)]): current authenticated user.
        file (UploadFile): The file to be uploaded.
        user_service(UserService): Injected user service.

    Returns:
        JSONResponse: Background task ID.
    """
    try:
        user = await user_service.get_current_active_user(token)
        file_name = file.filename
        shared_dir = "/shared-data"
        temp_file_path = os.path.join(shared_dir, file_name)

        with open(temp_file_path, "wb") as buffer:
            buffer.write(file.file.read())

        task = ingest_document.apply_async(args=[temp_file_path, file_name, str(user.id)], retry=False)

        return JSONResponse(
            content={"message": "File upload started", "task_id": task.id}
        )
    except Exception as e:
        return JSONResponse(
            content={"message": "File upload failed", "error": str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )



@router.websocket("/ws/query")
async def websocket_endpoint_for_question_and_answer(websocket: WebSocket):
    """
    Handle WebSocket connections for querying and answer.

    Args:
        websocket (WebSocket): The WebSocket connection.
    """

    await websocket.accept()

    user = None
    session = None

    try:
        # -------- AUTH --------
        user = await get_current_user_ws(websocket)

        # -------- CONNECT --------
        await websocket_manager.connect(str(user.id), websocket)

        # -------- DB SESSION --------
        session = SessionLocal()

        logger.info(f"WebSocket connected: user={user.username}")

        while True:
            user_query = await websocket.receive_text()
            logger.info(f"processing user query connected: {user_query}")
            await websocket_manager.send_personal_message(
                f"Processing your query: {user_query}", websocket
            )

            async for token in process_user_query(
                    session=session,
                    user_id=str(user.id),
                    user_query=user_query
            ):
                logger.info(f"stream response--- : {token}")
                await websocket_manager.send_personal_message(token, websocket)
            logger.info(f"query has been processed: {user_query}")
    except WebSocketDisconnect:
        logger.info(
            f"WebSocket disconnected: user={user.username if user else 'unauthenticated'}"
        )

    except Exception as e:
        logger.error(
            f"WebSocket error: user={user.username if user else 'unauthenticated'} | {e}"
        )
        await websocket.close(code=status.WS_1011_INTERNAL_ERROR)

    finally:
        if session:
            session.close()

        if user:
            websocket_manager.disconnect(str(user.id))


