import logging

# Configure a global logger format
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)


def get_logger(name: str):
    """
    Returns a logger instance for the given module.

    Usage:
        logger = get_logger(__name__)
        logger.info("message")
    """
    return logging.getLogger(name)


logger = get_logger(__name__);