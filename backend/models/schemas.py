"""
schemas.py
----------
Pydantic models that define the shape of data flowing in and out of the API.

These models are used by FastAPI for automatic request validation,
serialization, and OpenAPI docs generation.
"""

from datetime import datetime, timezone
from typing import List

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Request model
# ---------------------------------------------------------------------------
class DebateQuestion(BaseModel):
    """Incoming request body for POST /debate."""

    question: str = Field(
        ...,
        min_length=3,
        max_length=1000,
        description="The question the agents should debate.",
        examples=["Should I learn Python or JavaScript in 2026?"],
    )


# ---------------------------------------------------------------------------
# Per-agent response
# ---------------------------------------------------------------------------
class AgentResponse(BaseModel):
    """A single agent's contribution to the debate."""

    agent_name: str = Field(..., description="Display name of the agent.")
    response: str = Field(..., description="The agent's full text response.")
    # Defaults to the current UTC time when the object is created.
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="UTC timestamp when this response was produced.",
    )
    # Optional flag set to True when the agent call failed and we fell back
    # to a placeholder message (used by the error-handling requirement).
    error: bool = Field(
        default=False,
        description="True if this agent failed and produced a fallback message.",
    )


# ---------------------------------------------------------------------------
# Final verdict from the Judge agent
# ---------------------------------------------------------------------------
class FinalVerdict(BaseModel):
    """The Judge agent's synthesized conclusion."""

    conclusion: str = Field(
        ..., description="The final answer synthesizing all viewpoints."
    )
    confidence_score: int = Field(
        ...,
        ge=0,
        le=100,
        description="Confidence in the conclusion, from 0 to 100.",
    )
    contradictions: List[str] = Field(
        default_factory=list,
        description="List of contradictions found between the agents.",
    )
    reasoning_chain: str = Field(
        ...,
        description="Step-by-step reasoning that led to the conclusion.",
    )


# ---------------------------------------------------------------------------
# Top-level API response
# ---------------------------------------------------------------------------
class DebateResult(BaseModel):
    """Full response body returned by POST /debate."""

    question: str = Field(..., description="The original question.")
    debate_results: List[AgentResponse] = Field(
        ..., description="Ordered list of each agent's response."
    )
    final_verdict: FinalVerdict = Field(
        ..., description="The Judge's final synthesized verdict."
    )


# ---------------------------------------------------------------------------
# Health check response
# ---------------------------------------------------------------------------
class HealthResponse(BaseModel):
    """Response body for GET /health."""

    status: str = Field(default="ok")
    provider: str = Field(..., description="Active LLM provider.")
    model: str = Field(..., description="Active model name.")
