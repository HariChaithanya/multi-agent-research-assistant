"""Structured logging configuration for the research assistant."""

import logging
import sys
from typing import Any

from app.config import get_settings


def setup_logging() -> logging.Logger:
    """Configure root logging and return the application logger."""
    settings = get_settings()
    log_level = getattr(logging, settings.log_level.upper(), logging.INFO)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root = logging.getLogger()
    if not root.handlers:
        root.setLevel(log_level)
        root.addHandler(handler)
    else:
        root.setLevel(log_level)

    logger = logging.getLogger("research_assistant")
    logger.setLevel(log_level)
    return logger


def log_agent_event(logger: logging.Logger, agent: str, **fields: Any) -> None:
    """Log a structured agent lifecycle event."""
    extras = " | ".join(f"{key}={value}" for key, value in fields.items())
    logger.info("[%s] %s", agent, extras if extras else "completed")
