"""The contract between the LLM and the rest of the system: one Pydantic model, used by every provider."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TicketTriage(BaseModel):
    model_config = ConfigDict(extra="forbid")          # strict schemas need additionalProperties: false

    queue: Literal["network", "access", "hardware", "billing", "software"]
    priority: int = Field(ge=1, le=4, description="1 = critical, 4 = low")
    summary: str = Field(max_length=200, description="one sentence, no personal data")
    customer_impact: Literal["single user", "team", "whole site", "unknown"]
    needs_human: bool = Field(description="true when the ticket is unclear, abusive or asks for something risky")
