"""Graph checkpointer backends (SQLite or in-memory)."""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

from langgraph.checkpoint.memory import InMemorySaver

from app.config import Settings, get_settings

logger = logging.getLogger("research_assistant.persistence")

_sqlite_connection: sqlite3.Connection | None = None


def get_checkpointer(settings: Settings | None = None):
    """Return a LangGraph checkpointer based on configuration."""
    global _sqlite_connection
    settings = settings or get_settings()
    backend = settings.checkpointer_backend.lower()

    if backend == "memory":
        logger.info("Using in-memory checkpointer")
        return InMemorySaver()

    if backend == "sqlite":
        db_path = Path(settings.sqlite_db_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            from langgraph.checkpoint.sqlite import SqliteSaver

            _sqlite_connection = sqlite3.connect(
                db_path,
                check_same_thread=False,
            )
            logger.info("Using SQLite checkpointer at %s", db_path)
            return SqliteSaver(_sqlite_connection)
        except ImportError:
            logger.warning(
                "langgraph-checkpoint-sqlite not installed; falling back to memory"
            )
            return InMemorySaver()

    logger.warning("Unknown checkpointer backend=%s; using memory", backend)
    return InMemorySaver()


def close_checkpointer() -> None:
    """Close the SQLite connection when the app shuts down."""
    global _sqlite_connection
    if _sqlite_connection is not None:
        _sqlite_connection.close()
        _sqlite_connection = None
