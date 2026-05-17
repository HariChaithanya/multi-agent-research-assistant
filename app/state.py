"""Shared graph state for multi-agent research workflow."""

from typing import Annotated, TypedDict

from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage


def merge_search_results(
    existing: list[dict] | None, new: list[dict] | None
) -> list[dict]:
    """Append new search results while avoiding duplicate URLs."""
    merged = list(existing or [])
    seen = {item.get("url") for item in merged if item.get("url")}
    for item in new or []:
        url = item.get("url")
        if url and url in seen:
            continue
        merged.append(item)
        if url:
            seen.add(url)
    return merged


class ResearchState(TypedDict, total=False):
    """State passed between planner, search, summary, critic, and writer agents."""

    topic: str
    plan: list[str]
    search_results: Annotated[list[dict], merge_search_results]
    summaries: list[str]
    critique: str
    needs_more_research: bool
    final_report: str
    retry_count: int
    messages: Annotated[list[BaseMessage], add_messages]
