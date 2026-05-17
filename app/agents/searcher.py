"""Search agent: gathers technical information using Tavily."""

import logging

from app.logger import log_agent_event
from app.state import ResearchState
from app.tools.search_tool import run_web_search

logger = logging.getLogger("research_assistant.agents.searcher")


def searcher_node(state: ResearchState) -> dict:
    """Run web searches for each planned task (or follow-up queries)."""
    plan = state.get("plan") or []
    topic = state.get("topic", "")
    critique = state.get("critique", "")

    queries: list[str] = []
    if state.get("needs_more_research") and critique:
        focus = critique
        if "Focus:" in critique:
            focus = critique.split("Focus:", maxsplit=1)[-1].strip()
        queries.append(f"{topic} {focus}"[:400])
    else:
        queries.extend(plan[:5])
        if topic and not queries:
            queries.append(topic)

    all_results: list[dict] = []
    for query in queries:
        try:
            all_results.extend(run_web_search(query))
        except RuntimeError:
            logger.warning("Skipping failed search for query=%s", query)

    if not all_results and topic:
        all_results = run_web_search(topic)

    log_agent_event(
        logger,
        "searcher",
        queries=len(queries),
        results=len(all_results),
        retry_count=state.get("retry_count", 0),
    )
    return {"search_results": all_results}
