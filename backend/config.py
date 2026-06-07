"""
config.py
---------
Central configuration for the Multi-Agent Research Debate System.

Loads environment variables (API keys, model names, provider selection)
and exposes them as a single `settings` object that the rest of the
application can import.

Supports BOTH OpenAI and Anthropic providers. Switch between them with
the LLM_PROVIDER environment variable.
"""

import os
from functools import lru_cache

# python-dotenv loads variables from a local .env file during development.
# In production you would set real environment variables instead.
from dotenv import load_dotenv

# Load .env file (if present) into the process environment.
load_dotenv()


class Settings:
    """Application settings pulled from environment variables."""

    def __init__(self) -> None:
        # ------------------------------------------------------------------
        # LLM provider selection: "openai" or "anthropic"
        # ------------------------------------------------------------------
        self.LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "openai").lower()

        # ------------------------------------------------------------------
        # OpenAI configuration
        # ------------------------------------------------------------------
        self.OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
        # gpt-4o is fast and capable; gpt-4-turbo also works.
        self.OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o")

        # ------------------------------------------------------------------
        # Anthropic configuration
        # ------------------------------------------------------------------
        self.ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
        self.ANTHROPIC_MODEL: str = os.getenv(
            "ANTHROPIC_MODEL", "claude-3-5-sonnet-20241022"
        )

        # ------------------------------------------------------------------
        # Generation parameters shared by all agents
        # ------------------------------------------------------------------
        self.TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.7"))
        self.MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "800"))

        # ------------------------------------------------------------------
        # API / server configuration
        # ------------------------------------------------------------------
        self.HOST: str = os.getenv("HOST", "0.0.0.0")
        self.PORT: int = int(os.getenv("PORT", "8000"))

        # CORS: comma-separated list of allowed origins for the frontend.
        # "*" allows everything (fine for a hackathon / local dev).
        self.CORS_ORIGINS: list[str] = os.getenv(
            "CORS_ORIGINS", "*"
        ).split(",")

        # ------------------------------------------------------------------
        # Rate limiting (requests per minute per client IP)
        # ------------------------------------------------------------------
        self.RATE_LIMIT_PER_MINUTE: int = int(
            os.getenv("RATE_LIMIT_PER_MINUTE", "10")
        )

    # ----------------------------------------------------------------------
    # Validation helper
    # ----------------------------------------------------------------------
    def validate(self) -> None:
        """
        Ensure the selected provider has an API key configured.
        Raises a clear error early instead of failing deep inside an
        agent call.
        """
        if self.LLM_PROVIDER == "openai" and not self.OPENAI_API_KEY:
            raise ValueError(
                "LLM_PROVIDER is 'openai' but OPENAI_API_KEY is not set. "
                "Add it to your .env file."
            )
        if self.LLM_PROVIDER == "anthropic" and not self.ANTHROPIC_API_KEY:
            raise ValueError(
                "LLM_PROVIDER is 'anthropic' but ANTHROPIC_API_KEY is not set. "
                "Add it to your .env file."
            )
        if self.LLM_PROVIDER not in ("openai", "anthropic"):
            raise ValueError(
                f"Unknown LLM_PROVIDER '{self.LLM_PROVIDER}'. "
                "Use 'openai' or 'anthropic'."
            )


@lru_cache()
def get_settings() -> Settings:
    """Return a cached singleton Settings instance."""
    return Settings()


# Convenient module-level instance used across the codebase.
settings = get_settings()
