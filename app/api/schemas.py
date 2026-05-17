"""Pydantic models for API request and response bodies."""

from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    """Incoming research request payload."""

    topic: str = Field(..., min_length=3, description="Technical topic to research")
    thread_id: str | None = Field(
        default=None,
        description="Optional LangGraph thread id for checkpointing",
    )


class ResearchResponse(BaseModel):
    """Structured research workflow output."""

    topic: str
    plan: list[str]
    summaries: list[str]
    critique: str
    final_report: str
    retry_count: int
    source_count: int
