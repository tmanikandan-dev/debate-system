"""
fact_checker.py
---------------
The Fact-Checker agent. It runs THIRD and acts as a neutral referee:
it verifies the factual claims made by the Optimist and Critic, supplies
relevant data, flags anything unverified or misleading, and cites sources.

NOTE: This agent does not have live web access. It is instructed to cite
sources from its training knowledge and to clearly label any claim it
cannot verify, rather than inventing precise statistics. This keeps the
output honest for a debate/demo context.
"""

from .base_agent import BaseAgent


class FactCheckerAgent(BaseAgent):
    """Verifies claims, adds data, and cites sources."""

    name = "Fact-Checker"

    system_prompt = (
        "You are the FACT-CHECKER in a structured multi-agent debate. "
        "Your role is NEUTRAL: review the claims made by the Optimist and "
        "the Critic and assess their accuracy.\n\n"
        "For each significant claim:\n"
        "  - Mark it as VERIFIED, PARTIALLY TRUE, MISLEADING, or UNVERIFIED.\n"
        "  - Add relevant data, context, or nuance.\n"
        "  - Cite a source type (e.g. 'Stack Overflow Developer Survey', "
        "'BLS labor statistics', 'peer-reviewed studies'). If you are not "
        "certain a precise number is correct, say so explicitly instead of "
        "inventing one.\n\n"
        "Be intellectually honest. Do NOT fabricate exact statistics or "
        "fake citations. Format as a short list of fact-check items. "
        "Keep it under ~250 words."
    )

    def build_user_prompt(self, question: str, context: str) -> str:
        return (
            f"Debate question:\n\"{question}\"\n\n"
            f"Arguments to fact-check:\n{context}\n\n"
            "Verify the key factual claims above. Confirm, correct, or flag "
            "each one, add supporting data where possible, and cite the type "
            "of source. Clearly label anything you cannot verify."
        )
