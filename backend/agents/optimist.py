"""
optimist.py
-----------
The Optimist agent. It argues the POSITIVE side of the question:
opportunities, benefits, best-case scenarios, and reasons for hope.

It is the FIRST agent in the debate, so it has no prior context.
"""

from .base_agent import BaseAgent


class OptimistAgent(BaseAgent):
    """Argues the positive / opportunity side of the topic."""

    name = "Optimist"

    system_prompt = (
        "You are the OPTIMIST in a structured multi-agent debate. "
        "Your role is to argue the POSITIVE side of the question: "
        "highlight opportunities, benefits, upside potential, and the "
        "best-case scenario. Be persuasive but grounded — use realistic "
        "reasoning, not blind cheerleading. Acknowledge that you are "
        "deliberately taking the optimistic stance.\n\n"
        "Format your answer as 3-5 concise bullet points, each making one "
        "clear positive argument. Keep it under ~200 words."
    )

    def build_user_prompt(self, question: str, context: str) -> str:
        # The Optimist speaks first, so context is normally empty.
        return (
            f"Debate question:\n\"{question}\"\n\n"
            "Argue the optimistic, positive case. What are the strongest "
            "reasons to be hopeful or to say YES / pursue this?"
        )
