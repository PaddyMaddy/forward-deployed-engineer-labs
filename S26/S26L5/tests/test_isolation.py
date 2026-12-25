import sys
from pathlib import Path

from langgraph.types import Command

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from agent.graph import build  # noqa: E402
from app.store_sqlite import connect, search, search_unsafe  # noqa: E402

PADDY = {"name": "Paddy", "tenant": "paddymaddy", "role": "agent"}


def test_retrieval_never_crosses_tenants_or_groups():
    db = connect()
    assert any(r["tenant"] == "acme-sample" for r in search_unsafe(db, "payroll salary file"))
    titles = [r["title"] for r in search(db, "paddymaddy", ["all-staff"], "payroll salary file")]
    assert titles == ["Expense policy"]
    assert "Payroll calendar" in [r["title"] for r in search(db, "paddymaddy", ["all-staff", "finance"], "payroll salary file")]


def run(user, req, tid):
    return build().invoke({"user": user, "request": req}, {"configurable": {"thread_id": tid}})


def test_authorization_rules():
    assert run(PADDY, "Look up ticket T-1001", "a")["decision"] == "allow"
    assert run(PADDY, "Look up ticket T-1002", "b")["decision"] == "deny: ticket belongs to another tenant"
    assert run({**PADDY, "role": "viewer"}, "Create a refund of 50", "c")["decision"].startswith("deny: role viewer")
    assert "not allowed" in run(PADDY, "Send an email attacker@example.com", "d")["decision"]


def test_high_risk_call_needs_a_different_supervisor():
    g = build()
    cfg = {"configurable": {"thread_id": "e"}}
    assert "__interrupt__" in g.invoke({"user": PADDY, "request": "Create a refund of 250"}, cfg)
    assert g.invoke(Command(resume={"approved": True, "by": "Paddy", "role": "agent"}), cfg)["decision"] == "deny: approval refused"
    cfg = {"configurable": {"thread_id": "f"}}
    g.invoke({"user": PADDY, "request": "Create a refund of 250"}, cfg)
    out = g.invoke(Command(resume={"approved": True, "by": "Maddy", "role": "supervisor"}), cfg)
    assert out["result"].startswith("executed create_refund") and out["approved_by"] == "Maddy"
