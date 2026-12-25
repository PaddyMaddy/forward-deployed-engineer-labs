"""Durable inbox on SQLite: the single source of truth for "have we seen / done this event?".

accept()   INSERT ... ON CONFLICT DO NOTHING on the primary key webhook_id -> atomic de-duplication, survives restarts
claim()    BEGIN IMMEDIATE + UPDATE ... RETURNING -> exactly one worker gets a given event; a lease lets another worker
           take it over if the first one crashed
complete() / fail()  -> done, or pending again with exponential backoff, or dead after max attempts

On several hosts, use the same SQL on PostgreSQL (SELECT ... FOR UPDATE SKIP LOCKED) instead of SQLite.
"""
from __future__ import annotations

import hashlib
import sqlite3
import time
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS inbox (
  webhook_id      TEXT PRIMARY KEY,
  body            TEXT NOT NULL,
  body_sha256     TEXT NOT NULL,
  received_at     REAL NOT NULL,
  status          TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','processing','done','dead')),
  attempts        INTEGER NOT NULL DEFAULT 0,
  next_attempt_at REAL NOT NULL,
  lease_until     REAL,
  worker          TEXT,
  last_error      TEXT,
  result          TEXT,
  deliveries      INTEGER NOT NULL DEFAULT 1
);
CREATE INDEX IF NOT EXISTS inbox_ready ON inbox (status, next_attempt_at);
"""


class Conflict(Exception):
    """The same webhook-id arrived with a different body: never silently accept that."""


class Inbox:
    def __init__(self, path: str | Path = "inbox.db", max_attempts: int = 5, base_delay: float = 2.0, lease_seconds: float = 30.0):
        self.path, self.max_attempts, self.base_delay, self.lease = str(path), max_attempts, base_delay, lease_seconds
        with self._db() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript(SCHEMA)

    def _db(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=15, isolation_level=None)   # autocommit; we open transactions ourselves
        db.row_factory = sqlite3.Row
        return db

    def accept(self, webhook_id: str, body: bytes, now: float | None = None) -> bool:
        """True = new event stored. False = duplicate delivery (counted). Raises Conflict on id reuse."""
        now = time.time() if now is None else now
        digest = hashlib.sha256(body).hexdigest()
        with self._db() as db:
            cur = db.execute("INSERT INTO inbox (webhook_id, body, body_sha256, received_at, next_attempt_at) VALUES (?,?,?,?,?) "
                             "ON CONFLICT(webhook_id) DO NOTHING", (webhook_id, body.decode(), digest, now, now))
            if cur.rowcount == 1:
                return True
            row = db.execute("SELECT body_sha256 FROM inbox WHERE webhook_id=?", (webhook_id,)).fetchone()
            if row["body_sha256"] != digest:
                raise Conflict(webhook_id)
            db.execute("UPDATE inbox SET deliveries = deliveries + 1 WHERE webhook_id=?", (webhook_id,))
            return False

    def claim(self, worker: str, now: float | None = None) -> sqlite3.Row | None:
        now = time.time() if now is None else now
        db = self._db()
        try:
            db.execute("BEGIN IMMEDIATE")                       # one writer at a time: no two workers claim the same row
            row = db.execute(
                "UPDATE inbox SET status='processing', lease_until=?, worker=?, attempts=attempts+1 WHERE webhook_id = ("
                " SELECT webhook_id FROM inbox WHERE (status='pending' AND next_attempt_at<=?) OR (status='processing' AND lease_until<?)"
                " ORDER BY received_at LIMIT 1) RETURNING *", (now + self.lease, worker, now, now)).fetchone()
            db.execute("COMMIT")
            return row
        except Exception:
            db.execute("ROLLBACK")
            raise
        finally:
            db.close()

    def complete(self, webhook_id: str, worker: str, result: str) -> bool:
        with self._db() as db:
            return db.execute("UPDATE inbox SET status='done', result=?, lease_until=NULL WHERE webhook_id=? AND worker=? AND status='processing'",
                              (result, webhook_id, worker)).rowcount == 1

    def fail(self, webhook_id: str, worker: str, error: str, permanent: bool = False, now: float | None = None) -> str:
        now = time.time() if now is None else now
        with self._db() as db:
            attempts = db.execute("SELECT attempts FROM inbox WHERE webhook_id=?", (webhook_id,)).fetchone()["attempts"]
            if permanent or attempts >= self.max_attempts:
                db.execute("UPDATE inbox SET status='dead', last_error=?, lease_until=NULL WHERE webhook_id=? AND worker=?", (error, webhook_id, worker))
                return "dead"
            delay = min(300.0, self.base_delay * 2 ** (attempts - 1))
            db.execute("UPDATE inbox SET status='pending', last_error=?, next_attempt_at=?, lease_until=NULL WHERE webhook_id=? AND worker=?",
                       (error, now + delay, webhook_id, worker))
            return f"retry in {delay:.0f}s"

    def replay(self, webhook_id: str) -> bool:
        with self._db() as db:
            return db.execute("UPDATE inbox SET status='pending', attempts=0, next_attempt_at=?, last_error=NULL WHERE webhook_id=? AND status='dead'",
                              (time.time(), webhook_id)).rowcount == 1

    def stats(self) -> dict:
        with self._db() as db:
            out = {s: 0 for s in ("pending", "processing", "done", "dead")}
            out.update({r["status"]: r["n"] for r in db.execute("SELECT status, COUNT(*) n FROM inbox GROUP BY status")})
            out["deliveries"] = db.execute("SELECT COALESCE(SUM(deliveries),0) FROM inbox").fetchone()[0]
            return out

    def events(self, status: str | None = None) -> list[dict]:
        with self._db() as db:
            q = "SELECT webhook_id, status, attempts, deliveries, last_error, result FROM inbox" + (" WHERE status=?" if status else "") + " ORDER BY received_at"
            return [dict(r) for r in db.execute(q, (status,) if status else ())]
