"""
judge.py
--------
The Judge agent. It runs LAST and synthesizes everything:

  * Reads the Optimist, Critic, and Fact-Checker responses.
  * Resolves contradictions.
  * Produces a final conclusion + a confidence score (0-100).
  * Lists the contradictions it found.
  * Explains its step-by-step reasoning chain.

CRITICAL: The Judge must return STRICT JSON so the backend can parse it
into the FinalVerdict schema. We give it an explicit JSON contract and
also implement a defensive parser that handles common LLM formatting
quirks (markdown code fences, leading text, etc.).
"""

import json
import re
from typing import Any, Dict

from .base_agent import BaseAgent


class JudgeAgent(BaseAgent):
    """Synthesizes all viewpoints into a final structured verdict."""

    name = "Judge"

    system_prompt = (
        "You are the JUDGE in a structured multi-agent debate. You have "
        "heard the Optimist, the Critic, and the Fact-Checker. Your job is "
        "to weigh all viewpoints, resolve contradictions, and deliver a "
        "balanced FINAL VERDICT.\n\n"
        "You MUST respond with ONLY a valid JSON object (no markdown, no "
        "extra commentary) using EXACTLY these keys:\n"
        "{\n"
        '  "conclusion": "<a clear, balanced final answer, 2-4 sentences>",\n'
        '  "confidence_score": <integer 0-100 reflecting how confident you '
        'are in the conclusion>,\n'
        '  "contradictions": ["<each contradiction you found between the '
        'agents, as a short string>"],\n'
        '  "reasoning_chain": "<your step-by-step reasoning, written as '
        'numbered steps in a single string, e.g. \'1) ... 2) ... 3) ...\'>"\n'
        "}\n\n"
        "Rules: confidence_score must be an integer between 0 and 100. "
        "contradictions must be an array (use an empty array [] if none). "
        "Do not wrap the JSON in code fences. Output JSON only."
    )

    def build_user_prompt(self, question: str, context: str) -> str:
        return (
            f"Debate question:\n\"{question}\"\n\n"
            f"All agent arguments:\n{context}\n\n"
            "Now produce your final verdict as a strict JSON object with the "
            "keys: conclusion, confidence_score, contradictions, "
            "reasoning_chain."
        )

    # ------------------------------------------------------------------
    # Robust JSON parsing
    # ------------------------------------------------------------------
    def parse_verdict(self, raw: str) -> Dict[str, Any]:
        """
        Parse the Judge's raw text into a verdict dict.

        Handles common LLM quirks:
          * markdown ```json fences
          * leading / trailing prose around the JSON
          * missing or wrongly-typed fields (filled with safe defaults)
        """
        cleaned = raw.strip()

        # 1) Strip markdown code fences if present.
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?", "", cleaned).strip()
            cleaned = re.sub(r"```$", "", cleaned).strip()

        # 2) Extract the first {...} block in case there is surrounding text.
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            cleaned = match.group(0)

        # 3) Attempt to parse.
        try:
            data = json.loads(cleaned)
        except (json.JSONDecodeError, TypeError):
            # Fallback: wrap the whole raw text as the conclusion.
            return {
                "conclusion": raw.strip()[:1000]
                or "The judge could not produce a structured verdict.",
                "confidence_score": 50,
                "contradictions": [],
                "reasoning_chain": "The judge response could not be parsed "
                "as JSON; the raw text was used as the conclusion.",
            }

        # 4) Normalize / validate fields.
        return self._normalize(data, raw)

    @staticmethod
    def _normalize(data: Dict[str, Any], raw: str) -> Dict[str, Any]:
        """Coerce parsed data into safe, schema-compatible values."""

        # conclusion -> non-empty string
        conclusion = str(data.get("conclusion", "")).strip()
        if not conclusion:
            conclusion = "No clear conclusion was provided."

        # confidence_score -> int clamped 0..100
        try:
            score = int(round(float(data.get("confidence_score", 50))))
        except (ValueError, TypeError):
            score = 50
        score = max(0, min(100, score))

        # contradictions -> list of strings
        contradictions = data.get("contradictions", [])
        if isinstance(contradictions, str):
            contradictions = [contradictions]
        elif not isinstance(contradictions, list):
            contradictions = []
        contradictions = [str(c).strip() for c in contradictions if str(c).strip()]

        # reasoning_chain -> string
        reasoning = data.get("reasoning_chain", "")
        if isinstance(reasoning, list):
            # Join list items into numbered steps if the model returned a list.
            reasoning = " ".join(str(step) for step in reasoning)
        reasoning = str(reasoning).strip() or "No reasoning chain provided."

        return {
            "conclusion": conclusion,
            "confidence_score": score,
            "contradictions": contradictions,
            "reasoning_chain": reasoning,
        }
