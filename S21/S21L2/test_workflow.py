import json

import pytest
from langgraph.checkpoint.sqlite import SqliteSaver

import workflow

TICKETS = {t["id"]: t for t in json.load(open("data/tickets.json"))}


def cfg(t):
    return {"configurable": {"thread_id": t}}


@pytest.fixture
def saver(tmp_path):
    with SqliteSaver.from_conn_string(str(tmp_path / "cp.db")) as s:
        yield s


@pytest.mark.parametrize("tid,path", [("T-101", "billing"), ("T-102", "escalate: paged on-call"), ("T-103", "access"),
                                      ("T-104", "general"), ("T-105", "technical")])
def test_routing(saver, tid, path):
    out = workflow.build(saver).invoke(TICKETS[tid], cfg(tid))
    assert out["steps"][1] == path and out["reply"].endswith("- PaddyMaddy Support")


def test_retry_policy_absorbs_transient_failures(saver):
    workflow.FLAKY["fail_times"] = 2
    out = workflow.build(saver).invoke(TICKETS["T-105"], cfg("r"))
    assert out["steps"] == ["classify: technical/P3", "technical", "draft_reply"]


def test_crash_then_resume_from_the_checkpoint(tmp_path):
    db = str(tmp_path / "cp.db")
    workflow.FLAKY["fail_times"] = 3
    with SqliteSaver.from_conn_string(db) as s:
        with pytest.raises(ConnectionError):
            workflow.build(s).invoke(TICKETS["T-105"], cfg("c"))
    workflow.FLAKY["fail_times"] = 0
    with SqliteSaver.from_conn_string(db) as s:                      # a fresh connection, as after a restart
        app = workflow.build(s)
        assert app.get_state(cfg("c")).next == ("technical",)
        out = app.invoke(None, cfg("c"))
    assert out["steps"] == ["classify: technical/P3", "technical", "draft_reply"]   # classify did not run twice


def test_time_travel_fork(saver):
    app = workflow.build(saver)
    app.invoke(TICKETS["T-104"], cfg("f"))
    snap = next(s for s in app.get_state_history(cfg("f")) if s.next == ("general",))
    out = app.invoke(None, app.update_state(snap.config, {"category": "billing"}, as_node="classify"))
    assert out["steps"][-2] == "billing" and len(list(app.get_state_history(cfg("f")))) > 5
