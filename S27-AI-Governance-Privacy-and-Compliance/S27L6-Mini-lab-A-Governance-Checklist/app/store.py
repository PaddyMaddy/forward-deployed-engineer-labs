"""Conversation store with retention classes, legal hold, data-subject deletion and a tamper-evident audit log.

SQLite here; db/schema_pg.sql is the PostgreSQL version. Every change writes an audit entry whose hash covers the
previous entry's hash, so editing or deleting any past entry breaks the chain (verify_chain finds where).
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

from app.redaction import pseudonymize, redact

ROOT = Path(__file__).resolve().parent.parent
RETENTION = yaml.safe_load((ROOT / "config" / "retention.yaml").read_text(encoding="utf-8"))
GENESIS = "0" * 64


def connect(path: str = ":memory:") -> sqlite3.Connection:
    db = sqlite3.connect(path)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS conversations (id INTEGER PRIMARY KEY, tenant TEXT NOT NULL, user_ref TEXT NOT NULL,
        created_at TEXT NOT NULL, retention_class TEXT NOT NULL, tags TEXT NOT NULL DEFAULT '', question TEXT NOT NULL, answer TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS audit_log (id INTEGER PRIMARY KEY, ts TEXT NOT NULL, actor TEXT NOT NULL, action TEXT NOT NULL,
        resource TEXT NOT NULL, details TEXT NOT NULL, prev_hash TEXT NOT NULL, hash TEXT NOT NULL);
    CREATE TRIGGER IF NOT EXISTS audit_no_update BEFORE UPDATE ON audit_log BEGIN SELECT RAISE(ABORT, 'audit_log is append-only'); END;
    CREATE TRIGGER IF NOT EXISTS audit_no_delete BEFORE DELETE ON audit_log BEGIN SELECT RAISE(ABORT, 'audit_log is append-only'); END;
    """)
    return db


def audit(db: sqlite3.Connection, actor: str, action: str, resource: str, details: dict, ts: str) -> str:
    prev = (db.execute("SELECT hash FROM audit_log ORDER BY id DESC LIMIT 1").fetchone() or [GENESIS])[0]
    body = json.dumps({"ts": ts, "actor": actor, "action": action, "resource": resource, "details": details, "prev": prev}, sort_keys=True)
    h = hashlib.sha256(body.encode()).hexdigest()
    db.execute("INSERT INTO audit_log (ts, actor, action, resource, details, prev_hash, hash) VALUES (?, ?, ?, ?, ?, ?, ?)",
               (ts, actor, action, resource, json.dumps(details, sort_keys=True), prev, h))
    return h


def verify_chain(db: sqlite3.Connection) -> tuple[bool, int | None]:
    prev = GENESIS
    for rid, ts, actor, action, resource, details, prev_hash, h in db.execute(
            "SELECT id, ts, actor, action, resource, details, prev_hash, hash FROM audit_log ORDER BY id"):
        body = json.dumps({"ts": ts, "actor": actor, "action": action, "resource": resource, "details": json.loads(details), "prev": prev}, sort_keys=True)
        if prev_hash != prev or hashlib.sha256(body.encode()).hexdigest() != h:
            return False, rid
        prev = h
    return True, None


def save(db, tenant: str, user_email: str, question: str, answer: str, created_at: str, retention_class: str = "chat", tags: str = "") -> int:
    q, f1 = redact(question)
    a, f2 = redact(answer)
    cur = db.execute("INSERT INTO conversations (tenant, user_ref, created_at, retention_class, tags, question, answer) VALUES (?, ?, ?, ?, ?, ?, ?)",
                     (tenant, pseudonymize(user_email), created_at, retention_class, tags, q, a))
    audit(db, "copilot", "conversation.stored", f"conversation/{cur.lastrowid}", {"redacted": sorted(set(f1 + f2)), "class": retention_class}, created_at)
    return cur.lastrowid


def purge_expired(db, now: datetime, actor: str = "retention-job", dry_run: bool = False) -> dict:
    hold = RETENTION["legal_hold_tag"]
    removed = {}
    for cls, rule in RETENTION["classes"].items():
        if rule.get("delete") is False:
            continue
        cutoff = (now - timedelta(days=rule["days"])).isoformat()
        rows = [r[0] for r in db.execute("SELECT id FROM conversations WHERE retention_class = ? AND created_at < ? AND tags NOT LIKE ?",
                                         (cls, cutoff, f"%{hold}%"))]
        if rows and not dry_run:
            db.execute(f"DELETE FROM conversations WHERE id IN ({','.join('?' * len(rows))})", rows)
        removed[cls] = rows
    if not dry_run:
        audit(db, actor, "retention.purge", "conversations", {k: len(v) for k, v in removed.items()}, now.isoformat())
    return removed


def delete_user(db, user_email: str, actor: str, ts: str) -> int:
    """Data-subject erasure request: delete the user's conversations; the audit entry keeps only the pseudonym."""
    ref = pseudonymize(user_email)
    n = db.execute("DELETE FROM conversations WHERE user_ref = ? AND tags NOT LIKE ?", (ref, f"%{RETENTION['legal_hold_tag']}%")).rowcount
    audit(db, actor, "dsr.erasure", f"user/{ref}", {"deleted": n}, ts)
    return n


def iso(days_ago: int, now: datetime) -> str:
    return (now - timedelta(days=days_ago)).replace(tzinfo=timezone.utc).isoformat()
