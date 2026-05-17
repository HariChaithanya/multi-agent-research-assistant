"""Summarizer agent: condenses search results into technical insights."""

import logging

from langchain_core.messages import HumanMessage, SystemMessage

from app.llm import get_llm
from app.logger import log_agent_event
from app.state import ResearchState

logger = logging.getLogger("research_assistant.agents.summarizer")

SUMMARIZER_SYSTEM = """You are a technical research summarizer.
Synthesize the provided search results into concise, factual bullet insights.
Highlight key technologies, trade-offs, and credible findings.
Avoid speculation; note uncertainty when sources disagree."""


def _format_results(results: list[dict]) -> str:
    blocks = []
    for index, item in enumerate(results, start=1):
        blocks.append(
            f"Source {index}: {item.get('title', 'Untitled')}\n"
            f"URL: {item.get('url', 'N/A')}\n"
            f"{item.get('content', '')}"
        )
    return "\n\n---\n\n".join(blocks)


def summarizer_node(state: ResearchState) -> dict:
    """Summarize accumulated search results."""
    topic = state.get("topic", "")
    results = state.get("search_results") or []
    if not results:
        summary = "No search results were available to summarize."
        log_agent_event(logger, "summarizer", topic=topic, sources=0)
        return {"summaries": [summary]}

    llm = get_llm()
    response = llm.invoke(
        [
            SystemMessage(content=SUMMARIZER_SYSTEM),
            HumanMessage(
                content=(
                    f"Topic: {topic}\n\n"
                    f"Search results:\n{_format_results(results)}\n\n"
                    "Provide 5-8 bullet-point technical insights."
                )
            ),
        ]
    )
    summary_text = (response.content or "").strip()
    summaries = state.get("summaries") or []
    summaries = [*summaries, summary_text]

    log_agent_event(logger, "summarizer", topic=topic, sources=len(results))
    return {"summaries": summaries}
