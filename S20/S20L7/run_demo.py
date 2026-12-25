"""Five runs of the safe agent: approved, denied, blocked twice by validation (a protected user, a typo), and a failure that is rolled back.
python run_demo.py [approve|deny|protected|rollback|typo|all]"""
import json
import shutil
import sys

from langgraph.types import Command

import ops_tools as ops
from safe_agent import build


def show(title, state):
    print(f"\n=== {title}: status={state.get('status', 'waiting')}")
    for r in state.get("rejected", []):
        print(f"  BLOCKED {r['name']}({json.dumps(r['args'])}): {r['reason']}")
    for line in state.get("results", []):
        print("  " + line)
    users = json.loads((ops.SANDBOX / "directory.json").read_text())["users"]
    print("  directory now:", {u: ("enabled" if d["enabled"] else "disabled") + ("+vpn" if d["vpn"] else "") for u, d in users.items()})


def run(request, decision=None, title="", before_execute=None):
    ops.reset_sandbox()
    if before_execute:
        before_execute()
    app, cfg = build(), {"configurable": {"thread_id": title}}
    state = app.invoke({"request": request}, cfg)
    if "__interrupt__" in state:
        pending = state["__interrupt__"][0].value
        print(f"\n--- {title}: PAUSED for approval: {[(a['name'], a['args']) for a in pending['actions']]}")
        state = app.invoke(Command(resume=decision), cfg)
    show(title, state)
    return state


SCENARIOS = {
    "approve": lambda: run("Offboard contractor.sample today.", {"approve": True, "by": "Maddy"}, "approve"),
    "deny": lambda: run("Offboard contractor.sample today.", {"approve": False, "by": "Maddy"}, "deny"),
    "protected": lambda: run("Offboard paddy.admin please.", {"approve": True, "by": "Maddy"}, "protected"),
    "typo": lambda: run("Offboard contractor.sample --typo", {"approve": True, "by": "Maddy"}, "typo"),
    "rollback": lambda: run("Offboard contractor.sample today.", {"approve": True, "by": "Maddy"}, "rollback",
                            before_execute=lambda: shutil.rmtree(ops.SANDBOX / "home" / "contractor.sample")),
}

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    for name in (SCENARIOS if which == "all" else [which]):
        SCENARIOS[name]()
