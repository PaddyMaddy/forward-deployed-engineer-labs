"""Deterministic sample data: 50 customers (sample) with 4 tickets each, 2 agents."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from servicedesk.models import Agent, Customer, Ticket

SLA_HOURS = {"P1": 4, "P2": 8, "P3": 72, "P4": 120}


def seed(session: Session, customers: int = 50) -> None:
    session.add_all([Agent(id=1, name="Paddy", team="Network Operations"), Agent(id=2, name="Maddy", team="Service Desk")])
    start = datetime(2026, 11, 2, 9, 0, tzinfo=UTC)
    tid = 1
    for i in range(1, customers + 1):
        c = Customer(id=i, name=f"Customer {i:03d} (sample)", tier=("gold", "silver", "bronze")[i % 3])
        session.add(c)
        for k in range(4):
            prio = f"P{1 + (i + k) % 4}"
            opened = start + timedelta(hours=7 * tid)
            session.add(Ticket(id=tid, customer=c, agent_id=1 + tid % 2, title=f"Sample ticket {tid}", priority=prio,
                               status="open" if (i + k) % 3 == 0 else "resolved", opened_at=opened,
                               sla_due_at=opened + timedelta(hours=SLA_HOURS[prio])))
            tid += 1
    session.commit()
