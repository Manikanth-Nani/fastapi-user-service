# main.py
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware

from config.settings import settings
from config.logger import logger
from config.database import init_db
from config.vector_db import init_vector_db

from router import auth_router, user_router, rag_router, celery_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler.

    Responsibilities:
    - Initialize MongoDB (Beanie)
    - Initialize Postgres + pgvector
    - Prepare application-wide resources

    Why lifespan?
    - Ensures startup order
    - Prevents race conditions
    - Clean shutdown support
    """
    logger.info("🚀 Application startup initiated")

    # Initialize MongoDB (users, auth)
    await init_db()
    logger.info("✅ MongoDB initialized")

    # Initialize Postgres + pgvector
    init_vector_db()
    logger.info("✅ Postgres + pgvector initialized")

    yield

    logger.info("🛑 Application shutdown completed")


# ---------------------------------------------------------
# FastAPI Application
# ---------------------------------------------------------
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.API_VERSION,
    debug=settings.DEBUG,
    description="""
    User-aware RAG platform with:
    - JWT authentication
    - WebSocket-based streaming RAG
    - Hybrid search (BM25 + pgvector)
    - Celery background ingestion
    """,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------
# Routers
# ---------------------------------------------------------
app.include_router(auth_router.router, prefix="/auth", tags=["Auth"])
app.include_router(user_router.router, prefix="/user", tags=["User"])
app.include_router(celery_router.router, prefix="/celery", tags=["Celery"])
app.include_router(rag_router.router, prefix="/rag", tags=["RAG"])


# ---------------------------------------------------------
# Static / UI (WebSocket Test Page)
# ---------------------------------------------------------
templates = Jinja2Templates(directory="static")


@app.get("/", response_class=HTMLResponse)
async def websocket_chat_ui(request: Request):
    """
    Serves a simple WebSocket-based chat UI
    for testing streaming RAG responses.
    """
    return templates.TemplateResponse(
        "websocket_chat.html",
        {"request": request}
    )
