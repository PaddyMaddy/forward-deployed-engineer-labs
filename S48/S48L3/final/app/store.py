"""Review queue in SQLite (stands in for the client's PostgreSQL in production)."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone

from .models import Result


class Queue:
    def __init__(self, path: str = ":memory:"):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.execute("""CREATE TABLE IF NOT EXISTS invoices (id INTEGER PRIMARY KEY, file TEXT, status TEXT, result TEXT,
                           sap_document TEXT, reviewer TEXT, note TEXT, queue TEXT, sla_due TEXT,
                           updated TEXT)""")

    def add(self, file: str, result: Result) -> int:
        cur = self.db.execute("INSERT INTO invoices (file, status, result, updated) VALUES (?,?,?,?)",
                              (file, result.decision, result.model_dump_json(), _now()))
        self.db.commit()
        return cur.lastrowid

    def get(self, inv_id: int) -> dict | None:
        row = self.db.execute("SELECT * FROM invoices WHERE id = ?", (inv_id,)).fetchone()
        return {**dict(row), "result": json.loads(row["result"])} if row else None

    def result(self, inv_id: int) -> Result:
        return Result.model_validate_json(self.db.execute("SELECT result FROM invoices WHERE id = ?", (inv_id,)).fetchone()[0])

    def update(self, inv_id: int, **cols) -> None:
        if "result" in cols:
            cols["result"] = cols["result"].model_dump_json()
        sets = ", ".join(f"{k} = ?" for k in cols) + ", updated = ?"
        self.db.execute(f"UPDATE invoices SET {sets} WHERE id = ?", (*cols.values(), _now(), inv_id))
        self.db.commit()

    def list(self, status: str | None = None) -> list[dict]:
        q = "SELECT id, file, status, queue, sla_due, sap_document, reviewer, updated FROM invoices" + (" WHERE status = ?" if status else "") + " ORDER BY id"
        return [dict(r) for r in self.db.execute(q, (status,) if status else ())]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
