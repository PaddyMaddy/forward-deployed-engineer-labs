"""Tickets backend for the Next.js demos (sample data, in memory). Run: uvicorn backend.main:app --port 8000"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, Field

Queue = Literal["Network", "Hardware", "Software", "Access", "Inquiry"]
Status = Literal["new", "in_progress", "on_hold", "resolved"]


class TicketIn(BaseModel):
    title: str = Field(min_length=5, max_length=120)
    description: str = Field(default="", max_length=2000)
    priority: int = Field(ge=1, le=4)
    queue: Queue
    caller: EmailStr


class TicketPatch(BaseModel):
    status: Status | None = None
    assignee: str | None = None


class Ticket(TicketIn):
    number: str
    status: Status = "new"
    assignee: str | None = None
    opened_at: str


def _seed() -> dict[str, Ticket]:
    rows = [("Payroll export job failed overnight", 2, "Software", "in_progress", "Maddy"),
            ("VPN drops every 10 minutes (sample)", 2, "Network", "new", None),
            ("Invoice approval email not received", 3, "Inquiry", "new", None),
            ("Laptop battery swelling", 1, "Hardware", "in_progress", "Paddy"),
            ("Password reset link expired", 4, "Access", "resolved", "Maddy"),
            ("Warehouse scanner offline (sample)", 1, "Hardware", "new", None)]
    out = {}
    for i, (title, prio, queue, status, who) in enumerate(rows, 1):
        n = f"INC00100{i:02d}"
        out[n] = Ticket(number=n, title=title, description="", priority=prio, queue=queue, caller="paddy@paddymaddy.com",
                        status=status, assignee=who, opened_at=f"2026-11-30T0{i}:00:00Z")
    return out


DB = _seed()
app = FastAPI(title="PaddyMaddy tickets API (sample)", version="1.0.0")


def reset() -> None:
    DB.clear()
    DB.update(_seed())


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "tickets": len(DB)}


@app.get("/api/tickets")
def list_tickets(q: str = "", priority: int | None = None, status: Status | None = None) -> list[Ticket]:
    rows = [t for t in DB.values() if (not q or q.lower() in t.title.lower() or q.upper() == t.number)
            and (priority is None or t.priority == priority) and (status is None or t.status == status)]
    return sorted(rows, key=lambda t: (t.priority, t.opened_at))


@app.get("/api/tickets/{number}")
def get_ticket(number: str) -> Ticket:
    if number not in DB:
        raise HTTPException(404, f"{number} not found")
    return DB[number]


@app.post("/api/tickets", status_code=201)
def create_ticket(body: TicketIn) -> Ticket:
    number = f"INC0010{100 + len(DB) + 1:03d}"
    DB[number] = Ticket(**body.model_dump(), number=number, opened_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    return DB[number]


@app.patch("/api/tickets/{number}")
def patch_ticket(number: str, body: TicketPatch) -> Ticket:
    t = get_ticket(number)
    DB[number] = t.model_copy(update=body.model_dump(exclude_none=True))
    return DB[number]
