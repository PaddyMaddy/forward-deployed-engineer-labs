"""Load provider keys from the environment (.env) without ever printing them."""
from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


def mask(value: str) -> str:
    """Show only enough to recognise a key: first 4 and last 4 characters."""
    if not value:
        return "(not set)"
    if len(value) <= 12:
        return "*" * len(value)
    return f"{value[:4]}...{value[-4:]}"


@dataclass(frozen=True)
class Settings:
    openai_key: str
    anthropic_key: str
    gemini_key: str
    monthly_budget_usd: float

    def __repr__(self) -> str:  # never leak keys into logs or tracebacks
        return (f"Settings(openai={mask(self.openai_key)}, anthropic={mask(self.anthropic_key)}, "
                f"gemini={mask(self.gemini_key)}, budget=${self.monthly_budget_usd:.2f})")


def load_settings() -> Settings:
    load_dotenv()
    return Settings(
        openai_key=os.getenv("OPENAI_API_KEY", ""),
        anthropic_key=os.getenv("ANTHROPIC_API_KEY", ""),
        gemini_key=os.getenv("GEMINI_API_KEY", ""),
        monthly_budget_usd=float(os.getenv("LLM_MONTHLY_BUDGET_USD", "5")),
    )


if __name__ == "__main__":
    print(load_settings())
