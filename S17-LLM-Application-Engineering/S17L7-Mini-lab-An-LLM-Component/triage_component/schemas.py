"""Output contract of the triage component."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TriageAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    queue: Literal["network", "access", "hardware", "billing", "software"]
    priority: int = Field(ge=1, le=4)
    summary: str = Field(max_length=200)
    customer_impact: Literal["single user", "team", "whole site", "unknown"]
    needs_human: bool
    reply: str = Field(max_length=600, description="first reply to the user, at most 3 sentences")
    kb_used: list[str] = Field(default_factory=list, description="knowledge article numbers the reply relies on")
