# Multi-Agent Research Assistant

Production-style agentic research system where specialized LangGraph agents collaborate to plan, search, summarize, critique, and write structured technical reports.

## Architecture

```
User Query → Planner → Searcher → Summarizer → Critic ─┬→ Searcher (retry)
                                                        └→ Writer → Report
```

| Layer | Responsibility |
|-------|----------------|
| `app/agents/` | Planner, searcher, summarizer, critic, writer nodes |
| `app/tools/` | Tavily web search integration |
| `app/graph.py` | LangGraph orchestration and conditional routing |
| `app/state.py` | Shared typed state across agents |
| `app/api/` | FastAPI schemas and routes |
| `app/logger.py` | Structured application logging |
| `app/persistence.py` | SQLite or in-memory checkpointing |

## Prerequisites

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- OpenAI API key
- Tavily API key
- LangSmith API key (optional, for tracing)

## Setup

```bash
uv sync
cp .env.example .env
# Edit .env with your API keys
```

## Run the API

```bash
uv run research-api
# or
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
```

If port `8000` is unavailable on your machine, use `8080` or another free port.

## API

**Health check**

```bash
curl http://localhost:8080/health
```

**Research**

```bash
curl -X POST http://localhost:8080/research \
  -H "Content-Type: application/json" \
  -d "{\"topic\": \"LangGraph multi-agent orchestration patterns\"}"
```

Response includes `plan`, `summaries`, `critique`, `final_report`, `retry_count`, and `source_count`.

## Observability

Set `LANGSMITH_TRACING=true` and `LANGSMITH_API_KEY` in `.env` to trace runs in [LangSmith](https://smith.langchain.com/).

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_MODEL` | `gpt-4o-mini` | Chat model for agents |
| `MAX_RESEARCH_RETRIES` | `2` | Max critic-driven search loops |
| `CHECKPOINTER_BACKEND` | `sqlite` | `sqlite` or `memory` |
| `SQLITE_DB_PATH` | `data/checkpoints.sqlite` | Checkpoint database path |

## Project layout

```
app/
├── agents/       # Specialized agent nodes
├── tools/        # Tavily search tool
├── api/          # FastAPI routes and schemas
├── graph.py      # LangGraph workflow
├── state.py      # Shared ResearchState
├── config.py     # Environment configuration
├── logger.py     # Logging setup
├── persistence.py
└── main.py       # FastAPI app
```
