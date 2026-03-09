"""Logging configuration using loguru."""
import sys

from loguru import logger

from app.config import LOG_LEVEL


def setup_logger() -> None:
    """Configure loguru with level from config. Call once at startup."""
    logger.remove()
    logger.add(
        sys.stderr,
        level=LOG_LEVEL,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    )


def get_logger(name: str | None = None):
    """Return a logger; if name given, bind it for context."""
    if name:
        return logger.bind(name=name)
    return logger
