"""Settings from environment variables, read once (lru_cache) and injected with Depends(get_settings)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True)
class Settings:
    llm_provider: str = "local"            # local | anthropic | openai
    llm_model: str = ""                    # e.g. a current Claude or GPT model id when the provider is not local
    cors_origins: tuple[str, ...] = ("http://localhost:5173",)
    max_summary_words: int = 40


@lru_cache
def get_settings() -> Settings:
    return Settings(
        llm_provider=os.getenv("LLM_PROVIDER", "local"),
        llm_model=os.getenv("LLM_MODEL", ""),
        cors_origins=tuple(o for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if o),
        max_summary_words=int(os.getenv("MAX_SUMMARY_WORDS", "40")),
    )
