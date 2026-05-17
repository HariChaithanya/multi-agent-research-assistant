"""Shared LLM client factory."""

from functools import lru_cache

from langchain_openai import ChatOpenAI

from app.config import configure_langsmith, get_settings


@lru_cache
def get_llm() -> ChatOpenAI:
    """Return a configured ChatOpenAI instance."""
    configure_langsmith()
    settings = get_settings()
    return ChatOpenAI(
        model=settings.openai_model,
        temperature=settings.openai_temperature,
        api_key=settings.openai_api_key,
    )
