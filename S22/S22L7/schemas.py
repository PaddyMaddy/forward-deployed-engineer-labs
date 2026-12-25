"""The structured output every classifier (local baseline or vision model) must return."""
from typing import Literal

from pydantic import BaseModel, Field


class DocClassification(BaseModel):
    doc_type: Literal["invoice", "receipt", "shipping_label", "screenshot", "other"]
    confidence: float = Field(ge=0, le=1)
    key_fields: dict[str, str]
    readable: bool
