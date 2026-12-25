"""Tiny SQLite helpers shared by the monolith and the new service (each has its OWN database file)."""
import json
import sqlite3
from contextlib import contextmanager


@contextmanager
def connect(path: str):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        with conn:                      # one transaction: data change + outbox row commit together
            yield conn
    finally:
        conn.close()


def outbox(conn, entity: str, key: str, payload: dict) -> None:
    """Transactional outbox: the change event is written in the same transaction as the data change."""
    conn.execute("INSERT INTO outbox (entity, key, payload) VALUES (?, ?, ?)", (entity, key, json.dumps(payload)))
