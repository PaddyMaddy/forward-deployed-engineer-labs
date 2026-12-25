import asyncio
import json
import os
from pathlib import Path

import pytest

from agent import approve_cli, audit
from agent.graph import ask

Q = "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?"


def test_no_decision_means_rejected_and_nothing_written(monkeypatch):
    monkeypatch.setenv("ALLOW_WRITES", "true")
    s = asyncio.run(ask(Q))                                   # no approver: safe default
    assert s["write"]["status"] == "rejected" and "not done" in s["answer"]
    events = [json.loads(l)["event"] for l in Path(os.environ["AUDIT_LOG"]).read_text().splitlines()]
    assert events == ["proposal", "decision"]


def test_approved_write_is_executed_and_audited(monkeypatch):
    monkeypatch.setenv("ALLOW_WRITES", "true")
    seen = []
    s = asyncio.run(ask(Q, lambda p: seen.append(p) or {"approved": True, "by": "Maddy"}))
    assert seen[0]["tool"] == "create_incident" and s["write"]["result"]["number"].startswith("INC")
    entries = [json.loads(l) for l in Path(os.environ["AUDIT_LOG"]).read_text().splitlines()]
    assert [e["event"] for e in entries] == ["proposal", "decision", "write"] and entries[1]["by"] == "Maddy"
    assert audit.verify()[0]


def test_tampering_breaks_the_chain(monkeypatch):
    for i in range(3):
        audit.record("note", n=i)
    p = Path(os.environ["AUDIT_LOG"])
    lines = p.read_text().splitlines()
    e = json.loads(lines[1]); e["n"] = 99; lines[1] = json.dumps(e)
    p.write_text("\n".join(lines) + "\n")
    assert audit.verify() == (False, "chain broken at entry 2")


def test_a_cut_at_the_end_is_found_with_the_anchor():
    for i in range(3):
        audit.record("note", n=i)
    audit.anchor()
    p = Path(os.environ["AUDIT_LOG"])
    full = p.read_text()
    p.write_text("".join(full.splitlines(keepends=True)[:-1]))
    assert audit.verify() == (False, "log cut: 2 entries, but the anchor was set at entry 3")
    p.write_text(full)
    audit.record("note", n=3)                                 # new entries after the anchor are fine
    assert audit.verify() == (True, "4 entries, chain intact")


def test_a_rejection_needs_a_comment_and_keeps_it(monkeypatch):
    monkeypatch.setattr("sys.argv", ["approve_cli", Q, "--no"])
    with pytest.raises(SystemExit):
        approve_cli.main()
    monkeypatch.setattr("sys.argv", ["approve_cli", Q, "--no", "--comment", "Customer already called"])
    approve_cli.main()
    entries = [json.loads(l) for l in Path(os.environ["AUDIT_LOG"]).read_text().splitlines()]
    assert entries[-1]["event"] == "decision" and entries[-1]["comment"] == "Customer already called"


def test_sap_write_is_simulated_and_labelled():
    s = asyncio.run(ask("Order 5001: please unblock it, credit check cleared", lambda p: {"approved": True, "by": "Paddy"}))
    assert s["write"]["result"]["status"] == "SIMULATED" and "SIMULATED" in s["answer"]
    rec = json.loads(Path(os.environ["SAP_SIM_LOG"]).read_text().splitlines()[0])
    assert rec["label"] == "SIMULATED" and rec["would_send"]["method"] == "PATCH" and rec["block_before"] == "01"


def test_live_mode_against_a_read_only_sandbox_fails_clearly(monkeypatch):
    monkeypatch.setenv("SAP_WRITE_MODE", "live")
    s = asyncio.run(ask("Order 5001: please unblock it", lambda p: {"approved": True, "by": "Paddy"}))
    assert "SAP 405" in s["answer"] and "read-only" in s["answer"]
