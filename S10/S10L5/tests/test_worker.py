import json
from concurrent.futures import ThreadPoolExecutor

import pytest

from app.effects import ServiceNowNotes
from app.worker import process
from conftest import work_notes

EV = json.dumps({"type": "incident.created", "data": {"number": "INC0010002"}}).encode()


def test_two_workers_racing_add_one_note(inbox, notes):
    inbox.accept("msg_race", EV)
    with ThreadPoolExecutor(max_workers=2) as pool:
        worked = list(pool.map(lambda w: process(inbox, notes, w, log=lambda m: None), ["worker-a", "worker-b"]))
    assert sorted(worked) == [False, True]                     # exactly one worker got the event
    assert work_notes("INC0010002").count("[evt:msg_race]") == 1


def test_crash_after_the_side_effect_does_not_duplicate_it(inbox, notes):
    inbox.accept("msg_crash", EV, now=1000)
    with pytest.raises(SystemExit):
        process(inbox, notes, "worker-a", now=1000, crash_after_effect=True)
    assert inbox.stats()["processing"] == 1                   # note written, "done" never recorded
    assert not process(inbox, notes, "worker-b", now=1010)      # lease (30 s) still held by the dead worker
    logs = []
    assert process(inbox, notes, "worker-b", now=1031, log=logs.append)   # lease expired -> taken over
    assert logs == ["[worker-b] msg_crash done: note already on INC0010002 (skipped)"]
    assert work_notes("INC0010002").count("[evt:msg_crash]") == 1


def test_servicenow_down_retries_with_backoff_then_dead_then_replay(inbox, servers):
    down = ServiceNowNotes("http://127.0.0.1:9399", "u", "p")    # nothing listens on 9399
    inbox.accept("msg_down", EV, now=0)
    logs = []
    process(inbox, down, "w", now=0, log=logs.append)
    assert not process(inbox, down, "w", now=1, log=logs.append)   # not due before 2 s
    process(inbox, down, "w", now=2, log=logs.append)
    process(inbox, down, "w", now=6, log=logs.append)
    assert [line.split(" -> ")[1] for line in logs] == ["retry in 2s", "retry in 4s", "dead"]
    assert inbox.replay("msg_down") and inbox.stats()["pending"] == 1


def test_unknown_incident_is_permanent(inbox, notes):
    inbox.accept("msg_bad", json.dumps({"type": "incident.created", "data": {"number": "INC9999999"}}).encode(), now=0)
    logs = []
    process(inbox, notes, "w", now=0, log=logs.append)
    assert logs[0].endswith("-> dead") and inbox.stats()["dead"] == 1
