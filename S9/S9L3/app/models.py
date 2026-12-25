"""Request and response models: the API contract. Pydantic validates input and documents it in OpenAPI."""
from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class Priority(StrEnum):
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"


class Status(StrEnum):
    open = "open"
    in_progress = "in_progress"
    resolved = "resolved"


class TicketCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [
        {"title": "VPN drops every 10 minutes", "requester": "paddy@paddymaddy.com", "priority": "P2"}]})

    title: str = Field(min_length=5, max_length=200)
    requester: EmailStr
    priority: Priority = Priority.P3
    description: str | None = Field(default=None, max_length=5000)


class TicketUpdate(BaseModel):
    """PATCH body: every field optional; only the fields sent are changed."""
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=5, max_length=200)
    priority: Priority | None = None
    status: Status | None = None
    description: str | None = Field(default=None, max_length=5000)


class TicketReplace(TicketCreate):
    """PUT body: the full resource, so every field must be sent (description may be null)."""
    priority: Priority
    description: str | None = Field(max_length=5000)
    status: Status


class Ticket(BaseModel):
    id: int
    title: str
    requester: EmailStr
    priority: Priority
    status: Status
    description: str | None = None
    created_at: datetime
    updated_at: datetime


class TicketV2(BaseModel):
    """v2 of the response: 'title' became 'summary' and links were added. v1 clients are not affected."""
    id: int
    summary: str
    requester: EmailStr
    priority: Priority
    status: Status
    links: dict[str, str]


class TicketPage(BaseModel):
    items: list[Ticket]
    total: int
    limit: int
    offset: int


class Problem(BaseModel):
    """Error body (RFC 9457 problem details, the fields this API uses)."""
    type: str = "about:blank"
    title: str
    status: int
    detail: str | None = None
