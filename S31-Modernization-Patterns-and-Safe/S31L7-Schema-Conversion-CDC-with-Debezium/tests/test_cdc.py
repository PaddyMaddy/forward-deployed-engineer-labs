"""Schema conversion and reconciliation, tested with the change events captured from the real lab run
(samples/debezium_events.jsonl), so no Docker is needed for the tests."""
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

from cdc.transform import action, convert
from validate.reconcile import compare

EVENTS = [json.loads(x) for x in (Path(__file__).resolve().parents[1] / "samples" / "debezium_events.jsonl").read_text().splitlines()]


def replay(events):
    target = {}
    for e in events:
        kind, data = action(e)
        if kind == "upsert":
            target[data["id"]] = {k: data[k] for k in ("id", "name", "status", "credit_limit", "customer_since")}
        else:
            target.pop(data["id"], None)
    return target


def test_ops_in_the_capture():
    assert [e["op"] for e in EVENTS] == ["r", "r", "r", "r", "u", "c", "d"]


def test_convert_legacy_row():
    row = convert(EVENTS[0]["after"])
    assert row == {"id": 1000100, "name": "PaddyMaddy Retail (sample)", "status": "active", "credit_limit": Decimal("50000.00"), "customer_since": date(2024, 3, 4)}


def test_replay_gives_final_state_and_is_idempotent():
    once = replay(EVENTS)
    twice = replay(EVENTS + EVENTS[4:])            # at-least-once delivery: some events arrive again
    assert once == twice and sorted(once) == [1000100, 1000101, 1000102, 1000104]
    assert once[1000101]["credit_limit"] == Decimal("45000.00") and once[1000101]["status"] == "active"


def test_reconcile_finds_a_wrong_value():
    final_source = [e["after"] for e in EVENTS[:4] if e["after"]["cust_no"] not in ("0001000101", "0001000103")]
    final_source += [EVENTS[4]["after"], EVENTS[5]["after"]]
    target = list(replay(EVENTS).values())
    assert compare(final_source, target)["diffs"] == []
    target[1] = {**target[1], "credit_limit": Decimal("4500.00")}
    r = compare(final_source, target)
    assert r["diffs"] == [(1000101, "credit_limit", Decimal("45000.00"), Decimal("4500.00"))]
