"""Critic agent: evaluates summaries and decides if more research is needed."""

import json
import logging
import re

from langchain_core.messages import HumanMessage, SystemMessage

from app.config import get_settings
from app.llm import get_llm
from app.logger import log_agent_event
from app.state import ResearchState

logger = logging.getLogger("research_assistant.agents.critic")

CRITIC_SYSTEM = """You are a rigorous technical research critic.
Review the summaries for completeness, accuracy signals, and gaps.
Respond with JSON only:
{
  "needs_more_research": true|false,
  "critique": "short explanation of gaps or approval",
  "follow_up_focus": "optional focus area for another search round"
}"""


def _parse_critique(content: str) -> dict:
    content = content.strip()
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
    return {
        "needs_more_research": False,
        "critique": content,
        "follow_up_focus": "",
    }


def critic_node(state: ResearchState) -> dict:
    """Critique summaries and set routing flags."""
    topic = state.get("topic", "")
    summaries = state.get("summaries") or []
    retry_count = state.get("retry_count", 0)
    settings = get_settings()

    combined = "\n\n".join(summaries)
    llm = get_llm()
    response = llm.invoke(
        [
            SystemMessage(content=CRITIC_SYSTEM),
            HumanMessage(
                content=(
                    f"Topic: {topic}\n"
                    f"Retry count: {retry_count}\n"
                    f"Max retries: {settings.max_research_retries}\n\n"
                    f"Summaries:\n{combined}"
                )
            ),
        ]
    )
    parsed = _parse_critique(response.content or "")
    needs_more = bool(parsed.get("needs_more_research", False))
    critique = str(parsed.get("critique", "")).strip()
    follow_up = str(parsed.get("follow_up_focus", "")).strip()
    if follow_up:
        critique = f"{critique} Focus: {follow_up}".strip()

    if retry_count >= settings.max_research_retries:
        needs_more = False
        if not critique:
            critique = "Maximum research retries reached; proceeding to report."

    new_retry = retry_count + 1 if needs_more else retry_count
    log_agent_event(
        logger,
        "critic",
        needs_more_research=needs_more,
        retry_count=new_retry,
    )
    return {
        "critique": critique,
        "needs_more_research": needs_more,
        "retry_count": new_retry,
    }
