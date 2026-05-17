"""Application configuration loaded from environment variables."""

from dataclasses import dataclass
from functools import lru_cache
import os

from dotenv import load_dotenv

load_dotenv()


def _env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    """Runtime settings for the research assistant."""

    openai_api_key: str
    tavily_api_key: str
    openai_model: str = "gpt-4o-mini"
    openai_temperature: float = 0.2
    langsmith_tracing: bool = True
    langsmith_project: str = "multi-agent-research-assistant"
    langsmith_api_key: str | None = None
    max_research_retries: int = 2
    tavily_max_results: int = 5
    checkpointer_backend: str = "sqlite"
    sqlite_db_path: str = "data/checkpoints.sqlite"
    log_level: str = "INFO"
    cors_origins: tuple[str, ...] = (
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    )


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    openai_api_key = os.getenv("OPENAI_API_KEY")
    tavily_api_key = os.getenv("TAVILY_API_KEY")
    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY is required")
    if not tavily_api_key:
        raise ValueError("TAVILY_API_KEY is required")

    return Settings(
        openai_api_key=openai_api_key,
        tavily_api_key=tavily_api_key,
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        openai_temperature=float(os.getenv("OPENAI_TEMPERATURE", "0.2")),
        langsmith_tracing=_env_bool("LANGSMITH_TRACING", True),
        langsmith_project=os.getenv(
            "LANGSMITH_PROJECT", "multi-agent-research-assistant"
        ),
        langsmith_api_key=os.getenv("LANGSMITH_API_KEY")
        or os.getenv("LANGSMITH_TRACING_API_KEY"),
        max_research_retries=int(os.getenv("MAX_RESEARCH_RETRIES", "2")),
        tavily_max_results=int(os.getenv("TAVILY_MAX_RESULTS", "5")),
        checkpointer_backend=os.getenv("CHECKPOINTER_BACKEND", "sqlite"),
        sqlite_db_path=os.getenv("SQLITE_DB_PATH", "data/checkpoints.sqlite"),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        cors_origins=_parse_cors_origins(os.getenv("CORS_ORIGINS")),
    )


def _parse_cors_origins(value: str | None) -> tuple[str, ...]:
    """Parse comma-separated CORS origins."""
    if not value:
        return (
            "http://127.0.0.1:5173",
            "http://localhost:5173",
        )
    origins = tuple(origin.strip() for origin in value.split(",") if origin.strip())
    return origins or ("http://127.0.0.1:5173", "http://localhost:5173")


def configure_langsmith(settings: Settings | None = None) -> None:
    """Enable LangSmith tracing when configured."""
    settings = settings or get_settings()
    if settings.langsmith_tracing:
        os.environ.setdefault("LANGCHAIN_TRACING_V2", "true")
        os.environ.setdefault("LANGCHAIN_PROJECT", settings.langsmith_project)
        if settings.langsmith_api_key:
            os.environ.setdefault("LANGCHAIN_API_KEY", settings.langsmith_api_key)
