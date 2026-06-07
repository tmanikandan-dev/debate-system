"""
base_agent.py
-------------
BaseAgent encapsulates everything common to all debating agents:

  * Constructing the correct LLM client (OpenAI or Anthropic) based on config.
  * A single `call_llm()` method that sends a system + user prompt and
    returns the text response.
  * Robust error handling so a failure in one agent does not crash the
    whole debate (the requirement: "If any agent fails, continue with the
    remaining agents").

Each concrete agent (Optimist, Critic, etc.) subclasses BaseAgent and
provides its own `name`, `system_prompt`, and `build_user_prompt()`.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from config import settings


class BaseAgent(ABC):
    """Abstract base class for all debate agents."""

    # Subclasses MUST override these two attributes.
    name: str = "BaseAgent"
    system_prompt: str = "You are a helpful assistant."

    def __init__(self) -> None:
        # Lazily build the LLM client once per agent instance.
        self.llm = self._build_llm()

    # ------------------------------------------------------------------
    # LLM client construction (provider-agnostic)
    # ------------------------------------------------------------------
    def _build_llm(self):
        """
        Build a LangChain chat model for the configured provider.

        We import inside the method so that the unused provider's SDK
        does not need to be importable at module load time.
        """
        if settings.LLM_PROVIDER == "openai":
            from langchain_openai import ChatOpenAI

            return ChatOpenAI(
                model=settings.OPENAI_MODEL,
                api_key=settings.OPENAI_API_KEY,
                temperature=settings.TEMPERATURE,
                max_tokens=settings.MAX_TOKENS,
            )

        elif settings.LLM_PROVIDER == "anthropic":
            from langchain_anthropic import ChatAnthropic

            return ChatAnthropic(
                model=settings.ANTHROPIC_MODEL,
                api_key=settings.ANTHROPIC_API_KEY,
                temperature=settings.TEMPERATURE,
                max_tokens=settings.MAX_TOKENS,
            )

        raise ValueError(f"Unsupported LLM_PROVIDER: {settings.LLM_PROVIDER}")

    # ------------------------------------------------------------------
    # Core LLM call with error handling
    # ------------------------------------------------------------------
    def call_llm(self, user_prompt: str) -> str:
        """
        Send the agent's system prompt + a user prompt to the LLM and
        return the text content.

        On any error (network, rate limit, bad key, etc.) we raise a
        RuntimeError with context. The workflow layer catches this and
        substitutes a fallback message, allowing the debate to continue.
        """
        from langchain_core.messages import SystemMessage, HumanMessage

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=user_prompt),
        ]

        try:
            result = self.llm.invoke(messages)
            # LangChain returns an AIMessage; `.content` holds the text.
            content = result.content
            # Some providers may return a list of content blocks; normalize.
            if isinstance(content, list):
                content = "".join(
                    block.get("text", "") if isinstance(block, dict) else str(block)
                    for block in content
                )
            return str(content).strip()
        except Exception as exc:  # noqa: BLE001 - we intentionally catch all
            raise RuntimeError(
                f"{self.name} agent failed to get an LLM response: {exc}"
            ) from exc

    # ------------------------------------------------------------------
    # Abstract method each agent must implement
    # ------------------------------------------------------------------
    @abstractmethod
    def build_user_prompt(self, question: str, context: str) -> str:
        """
        Build the user prompt for this agent.

        Args:
            question: The original debate question.
            context:  A formatted string containing previous agents'
                      responses (empty for the first agent).
        """
        raise NotImplementedError

    # ------------------------------------------------------------------
    # Public entry point used by the workflow
    # ------------------------------------------------------------------
    def run(self, question: str, context: str = "") -> str:
        """Build the prompt and return the LLM's text response."""
        prompt = self.build_user_prompt(question, context)
        return self.call_llm(prompt)
