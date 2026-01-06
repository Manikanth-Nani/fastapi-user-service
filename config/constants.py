# config/constants.py
"""
Application-wide constants (roles, queue names, cache keys, etc.)
Used everywhere in the codebase for consistency.
"""

from enum import Enum
import os

from dotenv import load_dotenv

# -----------------------------
# User Roles (RBAC)
# -----------------------------
class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"
    VIEWER = "viewer"     # optional: read-only role


# -----------------------------
# Token Keys / Namespaces
# -----------------------------
ACCESS_TOKEN_PREFIX = "access_token:"
REFRESH_TOKEN_PREFIX = "refresh_token:"


# -----------------------------
# Redis Cache Keys
# -----------------------------
USER_CACHE_KEY = "user_cache:"
SESSION_CACHE_PREFIX = "session:"
RATE_LIMIT_PREFIX = "rate_limit:"
RAG_RESULT_CACHE = "rag_result:"


# -----------------------------
# Celery / RabbitMQ Queue Names
# -----------------------------
class QueueNames(str, Enum):
    INGEST_QUEUE = "rag.ingest"
    EMBEDDING_QUEUE = "rag.embedding"
    CLEANUP_QUEUE = "rag.cleanup"
    NOTIFICATION_QUEUE = "notifications"
    EMAIL_QUEUE = "emails"


# -----------------------------
# File Upload Paths
# -----------------------------
UPLOAD_DIR = "uploads"
CHUNK_SIZE = 1000  # characters per RAG chunk


# -----------------------------
# FastAPI Tags (for documentation)
# -----------------------------
class ApiTags(str, Enum):
    AUTH = "Authentication"
    USERS = "Users"
    ADMIN = "Admin"
    FILES = "File Upload"
    RAG = "RAG Search"
    WEBSOCKET = "WebSocket"


# ---- JWT Prefix ----
JWT_TOKEN_PREFIX = "Bearer"

# ---- File Upload Settings ----
MAX_UPLOAD_SIZE_MB = 20
ALLOWED_EXTENSIONS = {"pdf", "txt", "docx"}

# ---- Vector Embedding Dimensions ----
# Default dimension for OpenAI text-embedding-3-small
EMBEDDING_DIMENSION = 1536

# ---- API Paths ----
API_PREFIX = "/api/v1"
AUTH_PREFIX = f"{API_PREFIX}/auth"
USER_PREFIX = f"{API_PREFIX}/users"
RAG_PREFIX = f"{API_PREFIX}/rag"

# ---- WebSocket Paths ----
WS_CHAT_ENDPOINT = "/ws/chat"



# Load environment variables from .env file
load_dotenv()

# JWT configuration
SECRET_KEY = os.getenv('CELERY_BROKER_URL')
ALGORITHM = "HS256"
JWT_ACCESS_TOKEN_EXPIRE_TIME = 50

# celery configuration
BROKER_URL = os.getenv('CELERY_BROKER_URL')
RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND')



# openai
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_EMBEDDING_MODEL = "text-embedding-3-small"
OPENAI_LLM_MODEL = "gpt-4o"
OPENAI_TEMPERATURE = 0.5
OPENAI_TOP_P = 1.0
OPENAI_MAX_TOKENS = 250


