"""Outbox relay: copy new outbox rows from one side to the other side's /internal/apply, in order, and remember the
last id sent (cursor) so a restart continues where it stopped. In production this is CDC (Debezium)."""
from __future__ import annotations

import json

from lab.db import connect


def relay(src_db: str, cursor_file, post) -> int:
    """post(json_body) -> response; returns the number of changes sent."""
    last = int(cursor_file.read_text()) if cursor_file.exists() else 0
    with connect(src_db) as c:
        rows = c.execute("SELECT id, entity, key, payload FROM outbox WHERE id > ? ORDER BY id", (last,)).fetchall()
    for r in rows:
        resp = post({"entity": r["entity"], "key": r["key"], "payload": json.loads(r["payload"])})
        if resp.status_code != 200:
            raise RuntimeError(f"apply failed for outbox id {r['id']}: {resp.status_code}")
        cursor_file.write_text(str(r["id"]))
    return len(rows)


def initial_load(src_db: str, post) -> int:
    with connect(src_db) as c:
        rows = [dict(r) for r in c.execute("SELECT * FROM invoices")]
    for p in rows:
        post({"entity": "invoice", "key": p["INV_NO"], "payload": p})
    return len(rows)
