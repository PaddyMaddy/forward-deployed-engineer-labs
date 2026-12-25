"""Report queries: the N+1 trap, its fix, and keyset pagination. QueryCounter shows how many SQL statements ran."""
from __future__ import annotations

from contextlib import contextmanager

from sqlalchemy import Engine, event, select
from sqlalchemy.orm import Session, selectinload

from servicedesk.models import Ticket


@contextmanager
def count_queries(engine: Engine):
    statements: list[str] = []

    def record(conn, cursor, statement, parameters, context, executemany):
        statements.append(statement)

    event.listen(engine, "before_cursor_execute", record)
    try:
        yield statements
    finally:
        event.remove(engine, "before_cursor_execute", record)


def p1_tickets_naive(session: Session) -> list[tuple[int, str]]:
    """1 query for the P1 tickets + 1 query per ticket for its customer = N+1."""
    out = []
    for ticket in session.scalars(select(Ticket).where(Ticket.priority == "P1").order_by(Ticket.id)):
        out.append((ticket.id, ticket.customer.name))                     # lazy load: one SELECT each time
    return out


def p1_tickets_fixed(session: Session) -> list[tuple[int, str]]:
    """selectinload: 1 query for the tickets + 1 query for all their customers (WHERE customers.id IN (...))."""
    stmt = (select(Ticket).where(Ticket.priority == "P1").order_by(Ticket.id)
            .options(selectinload(Ticket.customer)))
    return [(ticket.id, ticket.customer.name) for ticket in session.scalars(stmt)]


def page_open_tickets(session: Session, after_id: int = 0, limit: int = 20) -> list[Ticket]:
    """Keyset pagination: WHERE id > last id seen. Stable and fast on deep pages, unlike OFFSET."""
    stmt = (select(Ticket).where(Ticket.status == "open", Ticket.id > after_id)
            .order_by(Ticket.id).limit(limit))
    return list(session.scalars(stmt))
