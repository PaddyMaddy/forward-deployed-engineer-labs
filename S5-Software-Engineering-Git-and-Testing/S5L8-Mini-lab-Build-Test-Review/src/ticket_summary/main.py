"""Ticket summary service: the small production-ready service of the mini-lab."""

from __future__ import annotations

from collections import Counter

from fastapi import FastAPI
from pydantic import BaseModel, Field

from . import __version__

app = FastAPI(title="PaddyMaddy ticket summary", version=__version__)


class Ticket(BaseModel):
    number: str = Field(pattern=r"^INC\d{7}$")
    priority: int = Field(ge=1, le=4)
    queue: str
    open: bool = True


class Summary(BaseModel):
    total: int
    open: int
    by_priority: dict[str, int]
    by_queue: dict[str, int]
    oldest_critical: str | None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


@app.post("/summary", response_model=Summary)
def summary(tickets: list[Ticket]) -> Summary:
    open_t = [t for t in tickets if t.open]
    crit = sorted(t.number for t in open_t if t.priority == 1)
    return Summary(
        total=len(tickets),
        open=len(open_t),
        by_priority={f"P{k}": v for k, v in sorted(Counter(t.priority for t in open_t).items())},
        by_queue=dict(Counter(t.queue for t in open_t).most_common()),
        oldest_critical=crit[0] if crit else None,
    )
