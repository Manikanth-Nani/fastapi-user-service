# config/settings.py
"""
Application configuration using Pydantic Settings.

Responsibilities:
- Load environment variables from `.env`
- Provide strongly-typed, centralized configuration
- Ensure safe defaults for local development
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # =====================================================
    # Project Metadata
    # =====================================================
    PROJECT_NAME: str = "User-Aware RAG Platform"
    API_VERSION: str = "v1"
    DEBUG: bool = True

    # =====================================================
    # Security / JWT
    # =====================================================
    SECRET_KEY: str = "97a329fb2d71dd97dbd0c7668a8f80ae16be8ec69edd495ca3aaee45164244a5"
    REFRESH_SECRET_KEY: str = "97a329fb2d71dd97dbd0c7668a8f80ae16be8ec69edd495ca3aaee45164244a5"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 20

    JWT_ALGORITHM: str = "HS256"

    # =====================================================
    # MongoDB (User / Auth via Beanie)
    # =====================================================
    MONGO_URI: str = "mongodb://localhost:27017"
    MONGO_DB_NAME: str = "user_service_db"

    # =====================================================
    # Redis (Token blacklist, rate-limit, cache)
    # =====================================================
    REDIS_URL: str = "redis://localhost:6379/0"

    # =====================================================
    # RabbitMQ / Celery
    # =====================================================
    RABBITMQ_URL: str = "amqp://guest:guest@localhost:5672//"

    # =====================================================
    # Vector Database (Postgres + pgvector)
    # =====================================================
    POSTGRES_DATABASE_URL: str = (
        "postgresql+psycopg://postgres:password@localhost:5432/vector_db"
    )

    EMBEDDING_DIM: int = 1536  # OpenAI embeddings dimension

    # =====================================================
    # OpenAI Configuration
    # =====================================================
    OPENAI_API_KEY: str | None = None

    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    OPENAI_LLM_MODEL: str = "gpt-4o-mini"

    OPENAI_TEMPERATURE: float = 0.2
    OPENAI_TOP_P: float = 0.95
    OPENAI_MAX_TOKENS: int = 512

    TEXT_CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    # =====================================================
    # RAG Settings
    # =====================================================
    RAG_TOP_K: int = 5
    RAG_ENABLE_QUERY_REWRITE: bool = True

    # =====================================================
    # WebSocket Settings
    # =====================================================
    WS_HEARTBEAT_INTERVAL: int = 30  # seconds

    # Email configuration
    MAIL_USERNAME: str = "manikanthnani23@gmail.com"
    MAIL_PASSWORD: str = "tihv kmhv ojpx oamf"
    MAIL_FROM:str = "manikanthnani23@gmail.com"
    MAIL_PORT: int = 587
    MAIL_SERVER: str = "smtp.gmail.com"

    LOCALHOST_URL: str = "http://127.0.0.1:8000"
    EMAIL_SUBJECT: str = "email verification"
    EMAIL_BODY: str = """
        Hi,
            We need to verify your email address. click on the verification link: 
            {localhost}/auth/verify/{token}
            Thanks! 
        """
    EMAIL_SUBTYPE: str = "html"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings singleton
settings = Settings()
