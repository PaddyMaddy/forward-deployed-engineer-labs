"""Idempotent, order-aware event processing (the part that makes at-least-once delivery safe).

Kafka delivers a message again after a consumer crash or rebalance (at-least-once). The processor therefore
1. remembers every event_id it applied (a duplicate is skipped), and
2. keeps a version per ticket (an event older than the stored version is stale and skipped),
both in the same database transaction as the state change.
"""
from __future__ import annotations

import sqlite3

from events import TicketEvent


class Processor:
    def __init__(self, path: str = ":memory:"):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS processed (event_id TEXT PRIMARY KEY);
            CREATE TABLE IF NOT EXISTS ticket_state (ticket TEXT PRIMARY KEY, version INTEGER NOT NULL,
                                                     status TEXT NOT NULL, agent TEXT);
        """)

    def handle(self, e: TicketEvent) -> str:
        with self.db:                                            # one transaction: dedupe + state change together
            if self.db.execute("SELECT 1 FROM processed WHERE event_id = ?", (e.event_id,)).fetchone():
                return "duplicate"
            row = self.db.execute("SELECT version FROM ticket_state WHERE ticket = ?", (e.ticket,)).fetchone()
            self.db.execute("INSERT INTO processed VALUES (?)", (e.event_id,))
            if row and e.version <= row[0]:
                return "stale"
            status = {"opened": "open", "assigned": "in_progress", "commented": "in_progress", "resolved": "resolved"}[e.type]
            self.db.execute("""INSERT INTO ticket_state (ticket, version, status, agent) VALUES (?, ?, ?, ?)
                               ON CONFLICT (ticket) DO UPDATE SET version = excluded.version, status = excluded.status,
                               agent = coalesce(excluded.agent, ticket_state.agent)""",
                            (e.ticket, e.version, status, e.data.get("agent")))
            return "applied"

    def state(self) -> list[tuple]:
        return self.db.execute("SELECT ticket, version, status, agent FROM ticket_state ORDER BY ticket").fetchall()
