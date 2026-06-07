"""
main.py
-------
FastAPI application exposing the Multi-Agent Research Debate System.

Endpoints:
  * GET  /health  -> simple health/status check (no LLM call)
  * POST /debate  -> run the full 4-agent debate for a question
  * GET  /        -> tiny info page

Features:
  * CORS enabled for the React frontend.
  * Basic rate limiting (per client IP) via slowapi.
  * The blocking LangGraph debate runs in a threadpool so the async event
    loop is not blocked.
  * Validates API keys on startup so misconfiguration fails fast.

Run locally:
    python main.py
    # or
    uvicorn main:app --host 0.0.0.0 --port 8000 --reload
"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Rate limiting
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from config import settings
from models.schemas import (
    DebateQuestion,
    DebateResult,
    HealthResponse,
)
from graph.debate_workflow import run_debate


# ---------------------------------------------------------------------------
# Rate limiter setup (keyed by client IP)
# ---------------------------------------------------------------------------
limiter = Limiter(key_func=get_remote_address)

# ---------------------------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Multi-Agent Research Debate System",
    description=(
        "Four AI agents (Optimist, Critic, Fact-Checker, Judge) debate a "
        "question and produce a synthesized verdict with a confidence score."
    ),
    version="1.0.0",
)

# Attach the limiter to the app and register the 429 handler.
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ---------------------------------------------------------------------------
# CORS so the React frontend (localhost:3000) can call the API.
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Startup: validate configuration early.
# ---------------------------------------------------------------------------
@app.on_event("startup")
async def on_startup() -> None:
    # Raises a clear error if the selected provider's key is missing.
    settings.validate()
    print(
        f"[startup] Debate system ready. Provider={settings.LLM_PROVIDER} "
        f"Model={settings.OPENAI_MODEL if settings.LLM_PROVIDER == 'openai' else settings.ANTHROPIC_MODEL}"
    )


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.get("/")
async def root() -> dict:
    """Tiny info endpoint."""
    return {
        "name": "Multi-Agent Research Debate System",
        "endpoints": {
            "health": "GET /health",
            "debate": "POST /debate  (body: {\"question\": \"...\"})",
        },
    }


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Health check. Does NOT call the LLM."""
    model = (
        settings.OPENAI_MODEL
        if settings.LLM_PROVIDER == "openai"
        else settings.ANTHROPIC_MODEL
    )
    return HealthResponse(
        status="ok",
        provider=settings.LLM_PROVIDER,
        model=model,
    )


@app.post("/debate", response_model=DebateResult)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def debate(request: Request, payload: DebateQuestion) -> DebateResult:
    """
    Run the full multi-agent debate.

    The `request: Request` parameter is required by slowapi's limiter to
    identify the client. The validated body is in `payload`.

    The debate itself (synchronous LangGraph + LLM calls) is executed in a
    threadpool so it does not block FastAPI's async event loop.
    """
    result_dict = await run_in_threadpool(run_debate, payload.question)

    # run_debate already returns objects compatible with DebateResult.
    return DebateResult(**result_dict)


# ---------------------------------------------------------------------------
# Generic error handler so unexpected exceptions return clean JSON.
# ---------------------------------------------------------------------------
@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {exc}"},
    )


# ---------------------------------------------------------------------------
# Entry point for `python main.py`
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
    )
