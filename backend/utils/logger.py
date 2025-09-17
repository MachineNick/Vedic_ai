"""
Logging configuration and utilities.
"""

import os
import sys
from pathlib import Path
from typing import Optional
from loguru import logger
from config.settings import get_settings


def setup_logger(
    log_level: Optional[str] = None,
    log_file: Optional[str] = None,
    max_size: str = "10MB",
    backup_count: int = 5
) -> None:
    """
    Setup application logger with file and console handlers.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file
        max_size: Maximum size of log file before rotation
        backup_count: Number of backup files to keep
    """
    settings = get_settings()
    
    # Use settings if not provided
    if log_level is None:
        log_level = settings.logging.level
    if log_file is None:
        log_file = settings.logging.file
    
    # Remove default handler
    logger.remove()
    
    # Create logs directory if it doesn't exist
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Console handler
    logger.add(
        sys.stdout,
        level=log_level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
               "<level>{level: <8}</level> | "
               "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
               "<level>{message}</level>",
        colorize=True
    )
    
    # File handler with rotation
    logger.add(
        log_file,
        level=log_level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
        rotation=max_size,
        retention=backup_count,
        compression="zip"
    )
    
    # Add specific loggers for different components
    logger.add(
        f"{log_path.parent}/training.log",
        level="INFO",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {message}",
        rotation="50MB",
        retention=10,
        filter=lambda record: "training" in record["name"].lower()
    )
    
    logger.add(
        f"{log_path.parent}/api.log",
        level="INFO",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {message}",
        rotation="10MB",
        retention=5,
        filter=lambda record: "api" in record["name"].lower() or "route" in record["name"].lower()
    )


def get_logger(name: str = "vedic_ai"):
    """
    Get logger instance for a specific module.
    
    Args:
        name: Logger name (usually module name)
        
    Returns:
        Logger instance
    """
    return logger.bind(name=name)


class LoggerMixin:
    """Mixin class to add logging capabilities to any class."""
    
    @property
    def logger(self):
        """Get logger for this class."""
        return get_logger(self.__class__.__name__)
