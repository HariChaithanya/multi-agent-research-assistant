"""LangGraph workflow orchestration for the multi-agent research pipeline."""

from __future__ import annotations

import logging
from functools import lru_cache
from typing import Literal

from langgraph.graph import END, START, StateGraph

from app.agents import (
    critic_node,
    planner_node,
    searcher_node,
    summarizer_node,
    writer_node,
)
from app.config import configure_langsmith, get_settings
from app.persistence import get_checkpointer
from app.state import ResearchState

logger = logging.getLogger("research_assistant.graph")


def route_after_critic(state: ResearchState) -> Literal["searcher", "writer"]:
    """Route to another search round or finalize the report."""
    if state.get("needs_more_research"):
        logger.info(
            "Critic requested more research (retry_count=%s)",
            state.get("retry_count", 0),
        )
        return "searcher"
    return "writer"


def build_research_graph():
    """Construct and compile the multi-agent research workflow."""
    configure_langsmith()
    builder = StateGraph(ResearchState)

    builder.add_node("planner", planner_node)
    builder.add_node("searcher", searcher_node)
    builder.add_node("summarizer", summarizer_node)
    builder.add_node("critic", critic_node)
    builder.add_node("writer", writer_node)

    builder.add_edge(START, "planner")
    builder.add_edge("planner", "searcher")
    builder.add_edge("searcher", "summarizer")
    builder.add_edge("summarizer", "critic")
    builder.add_conditional_edges("critic", route_after_critic)
    builder.add_edge("writer", END)

    checkpointer = get_checkpointer()
    return builder.compile(checkpointer=checkpointer)


@lru_cache
def get_research_graph():
    """Return a cached compiled research graph."""
    return build_research_graph()


def run_research(topic: str, thread_id: str | None = None) -> ResearchState:
    """Execute the research workflow for a topic."""
    graph = get_research_graph()
    settings = get_settings()
    config = {
        "configurable": {
            "thread_id": thread_id or f"research-{hash(topic) & 0xFFFFFFFF:08x}",
        }
    }
    initial_state: ResearchState = {
        "topic": topic.strip(),
        "plan": [],
        "search_results": [],
        "summaries": [],
        "critique": "",
        "final_report": "",
        "retry_count": 0,
        "needs_more_research": False,
    }

    logger.info("Starting research workflow for topic=%s", topic)
    result = graph.invoke(initial_state, config=config)
    logger.info(
        "Research complete (retries=%s, report_chars=%s)",
        result.get("retry_count", 0),
        len(result.get("final_report", "")),
    )
    if result.get("retry_count", 0) > settings.max_research_retries:
        logger.warning("Retry count exceeded configured maximum")
    return result
