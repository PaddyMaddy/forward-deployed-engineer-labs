import json
import shutil

import pytest
from langgraph.types import Command

import ops_tools as ops
from run_demo import run
from safe_agent import build


def users():
    return json.loads((ops.SANDBOX / "directory.json").read_text())["users"]


def test_high_risk_action_pauses_for_approval():
    ops.reset_sandbox()
    app, cfg = build(), {"configurable": {"thread_id": "t1"}}
    state = app.invoke({"request": "Offboard contractor.sample today."}, cfg)
    assert state["__interrupt__"][0].value["actions"] == [{"name": "delete_user", "args": {"user": "contractor.sample"}, "risk": "high"}]
    assert users()["contractor.sample"]["enabled"]                     # nothing ran before the approval
    assert app.invoke(Command(resume={"approve": True}), cfg)["status"] == "done" and "contractor.sample" not in users()


def test_denied_action_is_skipped_but_safe_ones_run():
    s = run("Offboard contractor.sample today.", {"approve": False, "by": "Maddy"}, "t2")
    assert s["rejected"][0]["reason"] == "denied by Maddy"
    assert users()["contractor.sample"] == {"name": "Contractor (sample)", "enabled": False, "vpn": False, "role": "contractor"}


def test_protected_account_and_bad_arguments_are_blocked():
    s = run("Offboard paddy.admin please.", {"approve": True}, "t3")
    assert len(s["rejected"]) == 4 and users()["paddy.admin"]["enabled"]
    s = run("Offboard contractor.sample --typo", {"approve": True}, "t4")
    assert s["rejected"][0]["reason"].startswith("invalid arguments")


def test_failure_rolls_back_in_reverse_order():
    s = run("Offboard contractor.sample today.", {"approve": True}, "t5",
            before_execute=lambda: shutil.rmtree(ops.SANDBOX / "home" / "contractor.sample"))
    assert s["status"] == "rolled back"
    assert [r.split(" ", 1)[0] for r in s["results"]] == ["OK", "OK", "FAILED", "ROLLBACK", "ROLLBACK"]
    assert users()["contractor.sample"]["enabled"] and users()["contractor.sample"]["vpn"]


def test_script_sandbox():
    ops.reset_sandbox()
    with pytest.raises(Exception):
        ops.ScriptArgs(script="../../bin/sh")                            # not in the allowlist
    with pytest.raises(PermissionError):
        ops.run_script("../ops_tools.py")
    assert ops.run_script("export_audit.py")["done"] == "audit.csv written with 3 users"
    assert (ops.SANDBOX / "audit.csv").exists() and not (ops.HERE / "audit.csv").exists()
