"""Logging configuration for the Intelligent Query System."""

import logging
import sys


def get_logger(name: str) -> logging.Logger:
    """Return a configured logger for the given module name.

    Logs to stdout with a consistent format. Log level is controlled
    by the LOG_LEVEL environment variable (default INFO).
    """
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    level = os_log_level()
    logger.setLevel(level)

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)
    formatter = logging.Formatter(
        "%(asctime)s | %(name)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.propagate = False
    return logger


def os_log_level() -> int:
    """Read LOG_LEVEL from environment, defaulting to INFO."""
    import os

    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    return getattr(logging, level_name, logging.INFO)
