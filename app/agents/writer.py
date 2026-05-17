"""Writer agent: produces the final structured research report."""

import logging

from langchain_core.messages import HumanMessage, SystemMessage

from app.llm import get_llm
from app.logger import log_agent_event
from app.state import ResearchState

logger = logging.getLogger("research_assistant.agents.writer")

WRITER_SYSTEM = """You are a senior technical writer.
Produce a professional research report in Markdown with these sections:
1. Executive Summary
2. Key Findings
3. Technical Analysis
4. Risks and Limitations
5. Recommendations
6. Sources

Be clear, structured, and cite URLs from the provided sources where relevant."""


def writer_node(state: ResearchState) -> dict:
    """Generate the final research report."""
    topic = state.get("topic", "")
    plan = state.get("plan") or []
    summaries = state.get("summaries") or []
    critique = state.get("critique", "")
    results = state.get("search_results") or []

    source_lines = [
        f"- [{item.get('title', 'Source')}]({item.get('url', '')})"
        for item in results
        if item.get("url")
    ]
    llm = get_llm()
    response = llm.invoke(
        [
            SystemMessage(content=WRITER_SYSTEM),
            HumanMessage(
                content=(
                    f"# Research Topic\n{topic}\n\n"
                    f"## Plan\n" + "\n".join(f"- {task}" for task in plan) + "\n\n"
                    f"## Summaries\n" + "\n\n".join(summaries) + "\n\n"
                    f"## Critic Review\n{critique}\n\n"
                    f"## Available Sources\n" + "\n".join(source_lines[:20])
                )
            ),
        ]
    )
    report = (response.content or "").strip()
    log_agent_event(logger, "writer", topic=topic, report_chars=len(report))
    return {"final_report": report, "needs_more_research": False}
