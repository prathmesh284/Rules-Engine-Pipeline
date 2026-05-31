"""Logging utilities for BRAHMO Rules Engine."""

import time
import logging
from contextlib import contextmanager
from typing import Optional

logger = logging.getLogger("brahmo")


def configure_logging(level: str = "INFO"):
    """Configure logging for the application."""
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    logging.basicConfig(
        level=numeric_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


@contextmanager
def log_operation(operation_name: str, details: Optional[str] = None):
    """Context manager for logging operations with timing."""
    message = operation_name
    if details:
        message = f"{operation_name} ({details})"
    
    logger.debug(f"Starting: {message}")
    start_time = time.time()
    
    try:
        yield
        elapsed_ms = (time.time() - start_time) * 1000
        logger.debug(f"Completed: {message} in {elapsed_ms:.2f}ms")
    except Exception as e:
        elapsed_ms = (time.time() - start_time) * 1000
        logger.error(f"Failed: {message} after {elapsed_ms:.2f}ms - {e}")
        raise


def time_operation(func):
    """Decorator for timing function execution."""
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        elapsed_ms = (time.time() - start_time) * 1000
        logger.debug(f"{func.__name__} executed in {elapsed_ms:.2f}ms")
        return result
    return wrapper
