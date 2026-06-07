"""
debate_workflow.py
------------------
The heart of the system: a LangGraph StateGraph that wires the four
agents into a sequential debate pipeline:

    START -> optimist -> critic -> fact_checker -> judge -> END

State flows through every node. Each agent node:
  1. Reads the question + accumulated context from the shared state.
  2. Runs its agent.
  3. Appends its AgentResponse to the state.
  4. (For debating agents) appends its text to the running context so the
     next agent can see it.

ERROR HANDLING REQUIREMENT:
  If an individual agent raises, we catch the error inside its node,
  record a fallback AgentResponse (with error=True), and continue the
  workflow with the remaining agents instead of aborting.
"""

from __future__ import annotations

from typing import List, TypedDict

from langgraph.graph import StateGraph, START, END

from agents import (
    OptimistAgent,
    CriticAgent,
    FactCheckerAgent,
    JudgeAgent,
)
from models.schemas import AgentResponse, FinalVerdict


# ---------------------------------------------------------------------------
# Shared graph state
# ---------------------------------------------------------------------------
class DebateState(TypedDict, total=False):
    """State object passed between graph nodes."""

    question: str
    context: str  # Running transcript of all responses so far.
    responses: List[AgentResponse]  # Ordered agent responses.
    final_verdict: FinalVerdict  # Populated by the judge node.


# ---------------------------------------------------------------------------
# Instantiate agents ONCE (they build their LLM client on construction).
# These are created lazily via a small factory so importing this module
# does not require API keys to be present (useful for tests / health checks).
# ---------------------------------------------------------------------------
_agents_cache: dict = {}


def _get_agents():
    """Lazily construct and cache the agent instances."""
    if not _agents_cache:
        _agents_cache["optimist"] = OptimistAgent()
        _agents_cache["critic"] = CriticAgent()
        _agents_cache["fact_checker"] = FactCheckerAgent()
        _agents_cache["judge"] = JudgeAgent()
    return _agents_cache


# ---------------------------------------------------------------------------
# Helper: run a debating agent safely and update state
# ---------------------------------------------------------------------------
def _run_debating_agent(state: DebateState, agent) -> DebateState:
    """
    Run one of the three debating agents (Optimist / Critic / Fact-Checker),
    catching errors so the debate can continue.
    """
    question = state["question"]
    context = state.get("context", "")
    responses = state.get("responses", [])

    try:
        text = agent.run(question, context)
        response = AgentResponse(agent_name=agent.name, response=text)
    except Exception as exc:  # noqa: BLE001 - continue-on-failure requirement
        # Fallback response so the workflow keeps going.
        text = (
            f"[{agent.name} was unable to respond due to an error: {exc}]"
        )
        response = AgentResponse(
            agent_name=agent.name, response=text, error=True
        )

    # Append to the ordered responses list.
    responses = responses + [response]

    # Append to the running context transcript for the next agent.
    new_context = f"{context}\n\n=== {agent.name} ===\n{text}".strip()

    return {
        **state,
        "responses": responses,
        "context": new_context,
    }


# ---------------------------------------------------------------------------
# Node functions
# ---------------------------------------------------------------------------
def optimist_node(state: DebateState) -> DebateState:
    return _run_debating_agent(state, _get_agents()["optimist"])


def critic_node(state: DebateState) -> DebateState:
    return _run_debating_agent(state, _get_agents()["critic"])


def fact_checker_node(state: DebateState) -> DebateState:
    return _run_debating_agent(state, _get_agents()["fact_checker"])


def judge_node(state: DebateState) -> DebateState:
    """
    Run the Judge agent. The judge produces structured JSON which we parse
    into a FinalVerdict. On failure we synthesize a safe fallback verdict.
    """
    judge = _get_agents()["judge"]
    question = state["question"]
    context = state.get("context", "")

    try:
        raw = judge.run(question, context)
        verdict_dict = judge.parse_verdict(raw)
        final_verdict = FinalVerdict(**verdict_dict)
    except Exception as exc:  # noqa: BLE001
        final_verdict = FinalVerdict(
            conclusion=(
                "The judge was unable to produce a verdict due to an "
                f"error: {exc}. Please review the individual agent "
                "arguments above."
            ),
            confidence_score=0,
            contradictions=[],
            reasoning_chain="Judge agent failed; no reasoning available.",
        )

    return {**state, "final_verdict": final_verdict}


# ---------------------------------------------------------------------------
# Build the StateGraph
# ---------------------------------------------------------------------------
def build_debate_graph():
    """
    Construct and compile the sequential debate StateGraph:

        START -> optimist -> critic -> fact_checker -> judge -> END
    """
    graph = StateGraph(DebateState)

    # Register nodes.
    graph.add_node("optimist", optimist_node)
    graph.add_node("critic", critic_node)
    graph.add_node("fact_checker", fact_checker_node)
    graph.add_node("judge", judge_node)

    # Wire the sequential edges.
    graph.add_edge(START, "optimist")
    graph.add_edge("optimist", "critic")
    graph.add_edge("critic", "fact_checker")
    graph.add_edge("fact_checker", "judge")
    graph.add_edge("judge", END)

    # Compile into a runnable workflow.
    return graph.compile()


# Compile once at import time (cheap; does not call any LLM).
_compiled_graph = None


def _get_compiled_graph():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_debate_graph()
    return _compiled_graph


# ---------------------------------------------------------------------------
# Public entry point used by the API layer
# ---------------------------------------------------------------------------
def run_debate(question: str) -> dict:
    """
    Execute the full debate for a given question and return a dict that
    matches the DebateResult schema:

        {
          "question": ...,
          "debate_results": [AgentResponse, ...],   # 3 debating agents
          "final_verdict": FinalVerdict
        }

    NOTE: The Judge's AgentResponse is intentionally NOT included in
    `debate_results` (per the spec's example output, which lists only the
    three debating agents); the Judge's output lives in `final_verdict`.
    """
    graph = _get_compiled_graph()

    initial_state: DebateState = {
        "question": question,
        "context": "",
        "responses": [],
    }

    final_state = graph.invoke(initial_state)

    all_responses: List[AgentResponse] = final_state.get("responses", [])
    final_verdict: FinalVerdict = final_state["final_verdict"]

    return {
        "question": question,
        "debate_results": all_responses,  # Optimist, Critic, Fact-Checker
        "final_verdict": final_verdict,
    }
