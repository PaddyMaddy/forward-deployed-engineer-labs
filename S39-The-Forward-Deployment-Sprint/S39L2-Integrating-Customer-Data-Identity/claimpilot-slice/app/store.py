"""A small SQLite store with the LLD tables the slice needs (production: PostgreSQL, same columns)."""
import json
import sqlite3
import uuid
from datetime import datetime, timezone

SCHEMA = """
CREATE TABLE claims (id TEXT PRIMARY KEY, idempotency_key TEXT UNIQUE NOT NULL, source_reference TEXT NOT NULL, channel TEXT NOT NULL,
  status TEXT NOT NULL, coreclaims_claim_no TEXT, version INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL);
CREATE TABLE extracted_fields (claim_id TEXT, field_name TEXT, value TEXT, confidence REAL, extractor TEXT, PRIMARY KEY (claim_id, field_name));
CREATE TABLE validations (claim_id TEXT, rule_id TEXT, result TEXT, rules_version TEXT);
CREATE TABLE review_tasks (id TEXT PRIMARY KEY, claim_id TEXT, reason TEXT, status TEXT, decision TEXT);
CREATE TABLE audit_events (id INTEGER PRIMARY KEY, claim_id TEXT, actor TEXT, action TEXT, detail TEXT, at TEXT);
"""


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Store:
    def __init__(self):
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def audit(self, claim_id, actor, action, detail):
        self.db.execute("INSERT INTO audit_events (claim_id, actor, action, detail, at) VALUES (?,?,?,?,?)", (claim_id, actor, action, json.dumps(detail), now()))

    def create_claim(self, key, ref, channel, actor):
        row = self.db.execute("SELECT id FROM claims WHERE idempotency_key = ?", (key,)).fetchone()
        if row:
            return row["id"], False
        cid = str(uuid.uuid4())
        self.db.execute("INSERT INTO claims (id, idempotency_key, source_reference, channel, status, created_at) VALUES (?,?,?,?,?,?)",
                        (cid, key, ref, channel, "received", now()))
        self.audit(cid, actor, "claim.created", {"channel": channel})
        return cid, True

    def set_status(self, cid, status, actor, **extra):
        sets = ", ".join(["status = ?", "version = version + 1"] + [f"{k} = ?" for k in extra])
        self.db.execute(f"UPDATE claims SET {sets} WHERE id = ?", (status, *extra.values(), cid))
        self.audit(cid, actor, "status." + status, extra)

    def claim(self, cid):
        row = self.db.execute("SELECT * FROM claims WHERE id = ?", (cid,)).fetchone()
        return dict(row) if row else None
