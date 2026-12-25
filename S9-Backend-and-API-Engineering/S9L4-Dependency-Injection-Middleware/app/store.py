"""In-memory ticket store (a database in later lectures). Thread-safe because sync endpoints run in a thread pool."""
from __future__ import annotations

import threading
from datetime import UTC, datetime

from app.models import Status, Ticket, TicketCreate


class TicketStore:
    def __init__(self) -> None:
        self._rows: dict[int, Ticket] = {}
        self._next = 1001
        self._lock = threading.Lock()

    def create(self, data: TicketCreate) -> Ticket:
        with self._lock:
            now = datetime.now(UTC)
            t = Ticket(id=self._next, status=Status.open, created_at=now, updated_at=now, **data.model_dump())
            self._rows[t.id] = t
            self._next += 1
            return t

    def get(self, ticket_id: int) -> Ticket | None:
        return self._rows.get(ticket_id)

    def list(self, status: Status | None, limit: int, offset: int) -> tuple[list[Ticket], int]:
        rows = [t for t in self._rows.values() if status is None or t.status == status]
        return rows[offset:offset + limit], len(rows)

    def update(self, ticket_id: int, changes: dict) -> Ticket | None:
        with self._lock:
            t = self._rows.get(ticket_id)
            if t is None:
                return None
            t = t.model_copy(update={**changes, "updated_at": datetime.now(UTC)})
            self._rows[ticket_id] = t
            return t

    def delete(self, ticket_id: int) -> bool:
        with self._lock:
            return self._rows.pop(ticket_id, None) is not None
