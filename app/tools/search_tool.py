"""Tavily web search tool integration."""

from __future__ import annotations

import logging
from typing import Any

from langchain_core.tools import tool
from tavily import TavilyClient

from app.config import get_settings

logger = logging.getLogger("research_assistant.tools.search")

MAX_QUERY_LENGTH = 400


def _normalize_query(query: str) -> str:
    """Trim queries to Tavily's maximum length."""
    cleaned = " ".join(query.split())
    if len(cleaned) <= MAX_QUERY_LENGTH:
        return cleaned
    return cleaned[: MAX_QUERY_LENGTH - 3].rstrip() + "..."


def _get_tavily_client() -> TavilyClient:
    settings = get_settings()
    return TavilyClient(api_key=settings.tavily_api_key)


def run_web_search(query: str, max_results: int | None = None) -> list[dict[str, Any]]:
    """
    Execute a Tavily web search and normalize results.

    Returns a list of dicts with title, url, and content fields.
    """
    settings = get_settings()
    max_results = max_results or settings.tavily_max_results
    query = _normalize_query(query)
    client = _get_tavily_client()

    try:
        response = client.search(
            query=query,
            search_depth="advanced",
            max_results=max_results,
            include_answer=False,
        )
    except Exception as exc:
        logger.exception("Tavily search failed for query=%s", query)
        raise RuntimeError(f"Web search failed: {exc}") from exc

    results: list[dict[str, Any]] = []
    for item in response.get("results", []):
        results.append(
            {
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("content", ""),
                "score": item.get("score"),
            }
        )
    logger.info("Tavily returned %d results for query=%s", len(results), query)
    return results


@tool
def tavily_search_tool(query: str) -> str:
    """Search the web for technical information about a topic."""
    results = run_web_search(query)
    if not results:
        return "No results found."
    lines = []
    for index, item in enumerate(results, start=1):
        lines.append(
            f"{index}. {item['title']}\nURL: {item['url']}\n{item['content']}"
        )
    return "\n\n".join(lines)
