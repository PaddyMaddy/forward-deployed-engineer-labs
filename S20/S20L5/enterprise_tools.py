"""Three enterprise tools with typed inputs and outputs, preconditions and postconditions:
an API tool (ServiceNow Table API), a database tool (read-only SQLite) and a file tool (sandboxed folder).
The functions are framework-free; openai_agents_app.py and claude_agent_app.py wrap the same functions."""
from __future__ import annotations

import os
import re
import sqlite3
from pathlib import Path
from typing import Literal

import httpx
from pydantic import BaseModel, Field

DATA = Path(__file__).parent / "data"
CONTRACTS = (DATA / "files" / "contracts").resolve()


class ToolError(Exception):
    """A precondition or postcondition failed: the message goes back to the model so it can correct itself."""


# ---------- API tool ----------
class Incident(BaseModel):
    number: str
    short_description: str
    priority: Literal["1", "2", "3", "4", "5"]
    state: str
    caller_id: str = ""


def servicenow() -> httpx.Client:
    """A real instance when SN_INSTANCE_URL is set (with SN_USER / SN_PASSWORD); otherwise the local mock, in process."""
    auth = (os.getenv("SN_USER", "paddy.admin"), os.getenv("SN_PASSWORD", "change-me-locally"))
    if os.getenv("SN_INSTANCE_URL"):
        return httpx.Client(base_url=os.environ["SN_INSTANCE_URL"], auth=auth, timeout=15, headers={"Accept": "application/json"})
    from fastapi.testclient import TestClient            # TestClient is an httpx.Client wired to the mock app
    import mock_servicenow
    client = TestClient(mock_servicenow.app)
    client.auth = auth
    return client


def get_incident(number: str) -> Incident:
    if not re.fullmatch(r"INC\d{7}", number):                                    # precondition
        raise ToolError(f"'{number}' is not an incident number (format INC0010001)")
    with servicenow() as sn:
        r = sn.get("/api/now/table/incident", params={"sysparm_query": f"number={number}", "sysparm_limit": 1,
                                                       "sysparm_fields": "number,short_description,priority,state,caller_id"})
    r.raise_for_status()
    rows = r.json()["result"]
    if not rows:
        raise ToolError(f"incident {number} not found")
    inc = Incident(**rows[0])
    if inc.number != number:                                                     # postcondition
        raise ToolError("ServiceNow returned a different record")
    return inc


# ---------- database tool ----------
class Order(BaseModel):
    order_id: str
    customer: str
    status: str
    amount_usd: int
    created_at: str


class OrdersResult(BaseModel):
    customer: str
    status: str
    count: int
    total_usd: int
    orders: list[Order]


def query_orders(customer: str, status: Literal["pending", "shipped", "delivered", "any"] = "any") -> OrdersResult:
    if len(customer) > 80:                                                        # precondition
        raise ToolError("customer name too long")
    db = DATA / "orders.db"
    if not db.exists():
        raise ToolError("orders.db missing: run python setup_db.py")
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)                         # read-only connection
    try:
        sql = "SELECT order_id, customer, status, amount_usd, created_at FROM orders WHERE customer = ?"
        args: list = [customer]
        if status != "any":
            sql += " AND status = ?"
            args.append(status)
        rows = con.execute(sql + " ORDER BY order_id LIMIT 50", args).fetchall()    # parameters, never f-strings
    finally:
        con.close()
    orders = [Order(order_id=a, customer=b, status=c, amount_usd=d, created_at=e) for a, b, c, d, e in rows]
    result = OrdersResult(customer=customer, status=status, count=len(orders), total_usd=sum(o.amount_usd for o in orders), orders=orders)
    assert result.total_usd >= 0                                                  # postcondition
    return result


# ---------- file tool ----------
class Contract(BaseModel):
    name: str
    text: str
    chars: int = Field(description="length of the text")


def read_contract(name: str) -> Contract:
    path = (CONTRACTS / name).resolve()
    if not path.is_relative_to(CONTRACTS):                                        # precondition: stay in the sandbox
        raise ToolError("access outside the contracts folder is not allowed")
    if path.suffix not in (".md", ".txt") or not path.is_file():
        raise ToolError(f"no contract named {name}; available: {', '.join(p.name for p in CONTRACTS.glob('*.md'))}")
    text = path.read_text(encoding="utf-8")
    if len(text) > 20_000:                                                        # keep the context window small
        raise ToolError("contract too large; ask for a section")
    return Contract(name=name, text=text, chars=len(text))


# ---------- the structured final answer ----------
class TriageReport(BaseModel):
    incident: str
    priority: str
    customer: str
    pending_orders: int
    value_at_risk_usd: int
    resolve_within_hours: int = Field(description="from the customer contract")
    credit_per_late_hour_pct: float
    recommendation: str
    sources: list[str]
