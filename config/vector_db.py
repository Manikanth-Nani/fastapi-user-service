
from sqlalchemy import text
from sqlmodel import create_engine, SQLModel
from config.settings import settings
from config.logger import get_logger

logger = get_logger(__name__)

engine = create_engine(settings.POSTGRES_DATABASE_URL, echo=False)


def init_vector_db():
    """
    Initialize the Postgres DB with pgvector extension,
    create tables, and ensure vector index exists.
    """
    try:
        logger.info("Initializing Vector DB...")

        with engine.connect() as conn:
            # Create pgvector extension
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
            logger.info("pgvector extension ensured.")

        # Create tables (SQLModel)
        SQLModel.metadata.create_all(engine)
        logger.info("Vector DB tables created.")

        logger.info("Vector DB initialization complete.")

    except Exception as e:
        logger.error(f"Vector DB initialization failed: {e}")
        raise
