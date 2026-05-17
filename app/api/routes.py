"""FastAPI route handlers."""

import logging

from fastapi import APIRouter, HTTPException

from app.api.schemas import ResearchRequest, ResearchResponse
from app.graph import run_research

logger = logging.getLogger("research_assistant.api")
router = APIRouter()


@router.post("/research", response_model=ResearchResponse)
def research(request: ResearchRequest) -> ResearchResponse:
    """Run the multi-agent research workflow for a topic."""
    try:
        result = run_research(request.topic, thread_id=request.thread_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Research workflow failed")
        raise HTTPException(
            status_code=500,
            detail="Research workflow failed. Check logs for details.",
        ) from exc

    return ResearchResponse(
        topic=result.get("topic", request.topic),
        plan=result.get("plan") or [],
        summaries=result.get("summaries") or [],
        critique=result.get("critique", ""),
        final_report=result.get("final_report", ""),
        retry_count=result.get("retry_count", 0),
        source_count=len(result.get("search_results") or []),
    )
