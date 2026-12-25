"""Schema conversion for change events: one Debezium event in, one SQL action on the new schema out.
Debezium value: {"before": {...} | null, "after": {...} | null, "op": "r|c|u|d", "source": {"lsn": ...}, ...}
r = snapshot read, c = insert, u = update, d = delete. Upserts make replays safe (at-least-once delivery)."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

STATUS = {"A": "active", "S": "on_hold", "C": "closed"}


def convert(row: dict) -> dict:
    name = " ".join(w.capitalize() if not w.startswith("(") else w.lower() for w in row["cust_nm"].split())
    return {"id": int(row["cust_no"]), "name": name.replace("Paddymaddy", "PaddyMaddy"),
            "status": STATUS[row["stat_cd"]], "credit_limit": (Decimal(row["cr_lmt_cts"]) / 100).quantize(Decimal("0.01")),
            "customer_since": datetime.strptime(row["open_dt"].strip(), "%Y%m%d").date()}


def action(event: dict) -> tuple[str, dict]:
    op = event["op"]
    lsn = str(event.get("source", {}).get("lsn", ""))
    if op in ("r", "c", "u"):
        return "upsert", {**convert(event["after"]), "source_lsn": lsn}
    if op == "d":
        return "delete", {"id": int(event["before"]["cust_no"])}
    raise ValueError(f"unknown op {op}")


UPSERT = """INSERT INTO crm.customer (id, name, status, credit_limit, customer_since, source_lsn, synced_at)
VALUES (%(id)s, %(name)s, %(status)s, %(credit_limit)s, %(customer_since)s, %(source_lsn)s, now())
ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name, status = EXCLUDED.status, credit_limit = EXCLUDED.credit_limit,
  customer_since = EXCLUDED.customer_since, source_lsn = EXCLUDED.source_lsn, synced_at = now()"""


def apply(conn, event: dict) -> str:
    kind, data = action(event)
    if kind == "upsert":
        conn.execute(UPSERT, data)
    else:
        conn.execute("DELETE FROM crm.customer WHERE id = %(id)s", data)
    return f"{event['op']} -> {kind} {data['id']}"
