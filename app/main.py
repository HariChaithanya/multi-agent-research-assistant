"""FastAPI application entrypoint."""

from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.config import configure_langsmith, get_settings
from app.logger import setup_logging
from app.persistence import close_checkpointer

load_dotenv()


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize logging and tracing on startup."""
    setup_logging()
    configure_langsmith()
    yield
    close_checkpointer()


app = FastAPI(
    title="Multi-Agent Research Assistant",
    description=(
        "Agentic research API powered by LangGraph, LangChain, OpenAI, and Tavily."
    ),
    version="0.1.0",
    lifespan=lifespan,
)
_settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(_settings.cors_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)


@app.get("/health")
def health() -> dict[str, str]:
    """Health check endpoint."""
    settings = get_settings()
    return {
        "status": "ok",
        "model": settings.openai_model,
        "checkpointer": settings.checkpointer_backend,
    }


def main() -> None:
    """CLI entrypoint for local development."""
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8080,
        reload=True,
    )


if __name__ == "__main__":
    main()
