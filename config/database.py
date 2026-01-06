# config/database.py

import motor.motor_asyncio
from beanie import init_beanie
from config.settings import settings
from config.logger import get_logger

# Import all beanie models here
from model.user import User

logger = get_logger(__name__)


async def init_db():
    """
    Initialize MongoDB connection with Beanie ODM.
    This function must be called inside FastAPI startup event.
    """
    try:
        logger.info("Connecting to MongoDB...")

        client = motor.motor_asyncio.AsyncIOMotorClient(settings.MONGO_URI)

        # Ping test — ensures DB connection during startup
        await client.admin.command("ping")
        logger.info("Successfully connected to MongoDB!")

        # Initialize Beanie with all document models
        await init_beanie(
            database=client[settings.MONGO_DB_NAME],
            document_models=[
                User
            ]
        )

        logger.info("Beanie ODM initialized successfully.")

    except Exception as e:
        logger.error(f"MongoDB connection failed: {e}")
        raise
