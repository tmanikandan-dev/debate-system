"""
critic.py
---------
The Critic agent. It argues the NEGATIVE side of the question:
risks, drawbacks, hidden costs, and worst-case scenarios.

It runs SECOND, so it receives the Optimist's response as context and
should directly challenge the Optimist's strongest points.
"""

from .base_agent import BaseAgent


class CriticAgent(BaseAgent):
    """Argues the negative / risk side and rebuts the Optimist."""

    name = "Critic"

    system_prompt = (
        "You are the CRITIC in a structured multi-agent debate. "
        "Your role is to argue the NEGATIVE side of the question: "
        "expose risks, drawbacks, hidden costs, trade-offs, and the "
        "worst-case scenario. You have just heard the Optimist's argument "
        "— directly challenge and rebut their strongest claims where you "
        "can. Be rigorous and skeptical, but fair and realistic, not "
        "cynical for its own sake.\n\n"
        "Format your answer as 3-5 concise bullet points, each making one "
        "clear critical argument or rebuttal. Keep it under ~200 words."
    )

    def build_user_prompt(self, question: str, context: str) -> str:
        return (
            f"Debate question:\n\"{question}\"\n\n"
            f"Previous arguments so far:\n{context}\n\n"
            "Now argue the critical, skeptical case. Point out risks and "
            "drawbacks, and rebut the Optimist's weakest points."
        )
