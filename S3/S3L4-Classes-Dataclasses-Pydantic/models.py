"""Classes four ways for one domain (support tickets), plus generators and context managers."""
from __future__ import annotations

import csv
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path

from pydantic import BaseModel, EmailStr, Field, ValidationError, field_validator


class Priority(int, Enum):
    CRITICAL = 1
    HIGH = 2
    MODERATE = 3
    LOW = 4


class Ticket:
    """A plain class: you write __init__, __repr__ and any rule yourself."""

    def __init__(self, number: str, title: str, priority: Priority):
        if not number.startswith("INC"):
            raise ValueError("ticket numbers start with INC")
        self.number, self.title, self.priority = number, title, priority

    def __repr__(self) -> str:
        return f"Ticket({self.number!r}, {self.title!r}, {self.priority.name})"

    def escalate(self) -> None:
        self.priority = Priority(max(1, self.priority - 1))


@dataclass(frozen=True, slots=True)
class TicketEvent:
    """A dataclass: generated __init__/__repr__/__eq__; frozen = immutable, slots = smaller and faster."""
    number: str
    kind: str
    at: datetime = field(default_factory=datetime.now)


class TicketIn(BaseModel):
    """A Pydantic model: validates and converts data that comes from outside (APIs, files, LLM output)."""
    title: str = Field(min_length=5, max_length=120)
    caller_email: EmailStr
    priority: Priority = Priority.MODERATE
    tags: list[str] = []

    @field_validator("tags")
    @classmethod
    def lower_unique(cls, v: list[str]) -> list[str]:
        return sorted({t.strip().lower() for t in v if t.strip()})


def read_tickets(path: Path) -> Iterator[TicketIn]:
    """A generator: yields one validated ticket at a time, so a 5 GB export never sits in memory."""
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            try:
                yield TicketIn(title=row["title"], caller_email=row["caller_email"],
                               priority=int(row["priority"]), tags=row["tags"].split(";"))
            except ValidationError as e:
                print(f"skipped row {row['title'][:30]!r}: {e.errors()[0]['msg']}")


@contextmanager
def timed(label: str) -> Iterator[None]:
    """A context manager: setup before the with-block, cleanup after it, even on errors."""
    start = time.perf_counter()
    try:
        yield
    finally:
        print(f"{label}: {(time.perf_counter() - start) * 1000:.1f} ms")


if __name__ == "__main__":
    t = Ticket("INC0010001", "Payroll export failed", Priority.HIGH)
    t.escalate()
    print(t)
    print(TicketEvent("INC0010001", "escalated", datetime(2026, 11, 30, 9, 0)))
    with timed("read tickets"):
        good = list(read_tickets(Path("data/tickets.csv")))
    print(f"{len(good)} valid tickets; first: {good[0].model_dump()}")
