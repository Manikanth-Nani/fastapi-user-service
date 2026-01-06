# config/redis_client.py

from redis.asyncio import Redis
from config.settings import settings
from config.logger import get_logger

logger = get_logger(__name__)


def get_redis_client():
    """
    Creates and returns a Redis client.
    Called once during startup and reused across the app.
    """
    try:

        return Redis.from_url(
            settings.REDIS_URL,
            decode_responses=True
        )
    except Exception as e:
        logger.error(f"Redis connection failed: {e}")
        raise


redis = get_redis_client()