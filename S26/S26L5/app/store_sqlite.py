"""Permission-aware retrieval with the same rules as db/schema.sql, on SQLite so it runs anywhere.

SQLite has no row-level security, so the tenant and group filter lives in the one query function every caller must use;
in PostgreSQL the RLS policy enforces it even if a developer forgets. The filter runs BEFORE similarity ranking.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from app.embed import cosine, embed

ROOT = Path(__file__).resolve().parent.parent


def connect(path: str = ":memory:") -> sqlite3.Connection:
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE documents (id INTEGER PRIMARY KEY, tenant_id TEXT NOT NULL, acl_groups TEXT NOT NULL, "
               "title TEXT NOT NULL, content TEXT NOT NULL, embedding TEXT NOT NULL)")
    for d in json.loads((ROOT / "data" / "documents.json").read_text(encoding="utf-8")):
        db.execute("INSERT INTO documents (tenant_id, acl_groups, title, content, embedding) VALUES (?, ?, ?, ?, ?)",
                   (d["tenant_id"], "," + ",".join(d["acl_groups"]) + ",", d["title"], d["content"], json.dumps(embed(d["title"] + " " + d["content"]))))
    return db


def search(db: sqlite3.Connection, tenant: str, groups: list[str], query: str, k: int = 3) -> list[dict]:
    group_sql = " OR ".join("acl_groups LIKE ?" for _ in groups)
    rows = db.execute(f"SELECT id, title, content, embedding FROM documents WHERE tenant_id = ? AND ({group_sql})",
                      [tenant] + [f"%,{g},%" for g in groups]).fetchall()
    q = embed(query)
    ranked = sorted(((cosine(q, json.loads(e)), i, t, c) for i, t, c, e in rows), reverse=True)[:k]
    return [{"id": i, "title": t, "similarity": round(s, 3)} for s, i, t, c in ranked]


def search_unsafe(db: sqlite3.Connection, query: str, k: int = 3) -> list[dict]:
    """What NOT to do: rank everything, then hope the prompt tells the model to ignore other tenants."""
    rows = db.execute("SELECT id, tenant_id, title, embedding FROM documents").fetchall()
    q = embed(query)
    ranked = sorted(((cosine(q, json.loads(e)), i, tn, t) for i, tn, t, e in rows), reverse=True)[:k]
    return [{"id": i, "tenant": tn, "title": t, "similarity": round(s, 3)} for s, i, tn, t in ranked]
