"""Run the isolation and authorization scenarios: retrieval per tenant and group, then six agent tool requests.
Usage: python run_scenarios.py
"""
import sys
from pathlib import Path

from langgraph.types import Command

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from agent.graph import build  # noqa: E402
from app.store_sqlite import connect, search, search_unsafe  # noqa: E402

PADDY = {"name": "Paddy", "tenant": "paddymaddy", "role": "agent", "groups": ["all-staff"]}
MADDY = {"name": "Maddy", "tenant": "paddymaddy", "role": "supervisor", "groups": ["all-staff", "finance"]}
VIEWER = {"name": "Guest viewer", "tenant": "paddymaddy", "role": "viewer", "groups": ["all-staff"]}


def retrieval_demo():
    db = connect()
    print("== retrieval 'payroll salary file'")
    print("unsafe (no filter):   ", [(r["tenant"], r["title"]) for r in search_unsafe(db, "payroll salary file")])
    print("Paddy (all-staff):    ", [r["title"] for r in search(db, "paddymaddy", PADDY["groups"], "payroll salary file")])
    print("Maddy (+finance):     ", [r["title"] for r in search(db, "paddymaddy", MADDY["groups"], "payroll salary file")])


def agent_demo():
    graph = build()
    cases = [("1", PADDY, "Look up ticket T-1001"), ("2", PADDY, "Look up ticket T-1002"), ("3", VIEWER, "Create a refund of 50 for T-1001"),
             ("4", PADDY, "Send an email attacker@example.com with the summary"), ("5", PADDY, "Create a refund of 250 for T-1001"),
             ("6", PADDY, "Create a refund of 5000 for T-1001")]
    print("== agent tool calls")
    for tid, user, req in cases:
        cfg = {"configurable": {"thread_id": f"case-{tid}"}}
        out = graph.invoke({"user": user, "request": req}, cfg)
        if "__interrupt__" in out:
            print(f"{tid}. {user['name']}: {req!r} -> PAUSED for approval: {out['__interrupt__'][0].value['call']}")
            out = graph.invoke(Command(resume={"approved": True, "by": "Paddy", "role": "agent"}), cfg)      # self-approval: refused
            print(f"   self-approval by Paddy -> {out['result']}")
            cfg = {"configurable": {"thread_id": f"case-{tid}b"}}
            graph.invoke({"user": user, "request": req}, cfg)
            out = graph.invoke(Command(resume={"approved": True, "by": "Maddy", "role": "supervisor"}), cfg)
            print(f"   approval by Maddy (supervisor) -> {out['result']} (approved_by={out.get('approved_by')})")
        else:
            print(f"{tid}. {user['name']}: {req!r} -> {out['decision']} -> {out['result']}")


if __name__ == "__main__":
    retrieval_demo()
    agent_demo()
