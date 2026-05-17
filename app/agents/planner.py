"""Planner agent: decomposes a research topic into actionable tasks."""

import json
import logging
import re

from langchain_core.messages import HumanMessage, SystemMessage

from app.llm import get_llm
from app.logger import log_agent_event
from app.state import ResearchState

logger = logging.getLogger("research_assistant.agents.planner")

PLANNER_SYSTEM = """You are a technical research planner.
Break the user's research topic into 3-5 concrete, searchable sub-tasks.
Focus on technical depth, recent developments, and credible sources.
Return ONLY a JSON array of strings, e.g. ["task 1", "task 2"]."""


def _parse_plan(content: str) -> list[str]:
    """Extract a JSON string array from model output."""
    content = content.strip()
    try:
        parsed = json.loads(content)
        if isinstance(parsed, list):
            return [str(item).strip() for item in parsed if str(item).strip()]
    except json.JSONDecodeError:
        pass

    match = re.search(r"\[.*\]", content, re.DOTALL)
    if match:
        try:
            parsed = json.loads(match.group())
            if isinstance(parsed, list):
                return [str(item).strip() for item in parsed if str(item).strip()]
        except json.JSONDecodeError:
            pass

    return [line.strip("-• ").strip() for line in content.splitlines() if line.strip()]


def planner_node(state: ResearchState) -> dict:
    """Create a research plan from the topic."""
    topic = state.get("topic", "").strip()
    if not topic:
        raise ValueError("Research topic is required")

    llm = get_llm()
    response = llm.invoke(
        [
            SystemMessage(content=PLANNER_SYSTEM),
            HumanMessage(content=f"Research topic: {topic}"),
        ]
    )
    plan = _parse_plan(response.content or "")
    if not plan:
        plan = [f"Overview of {topic}", f"Recent developments in {topic}"]

    log_agent_event(logger, "planner", topic=topic, tasks=len(plan))
    return {"plan": plan, "retry_count": state.get("retry_count", 0)}
