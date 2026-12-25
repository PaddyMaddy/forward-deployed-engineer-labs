from app.queue import Backoff, JobQueue
from app.worker import run_once


class Clock:
    def __init__(self):
        self.t = 1_000.0

    def __call__(self):
        return self.t


def job(number, simulate=None, jid=None):
    data = {"number": number, "short_description": "sample", "priority": 3}
    if simulate:
        data["simulate"] = simulate
    return {"id": jid or f"msg_{number}", "event": {"type": "incident.created", "data": data}, "attempts": 0}


def make(r, clock):
    return JobQueue(r, Backoff(base=1, cap=300, max_attempts=5), clock=clock, rnd=lambda: 1.0)   # rnd=1: worst case delay


def test_success_first_time(r):
    q, logs = make(r, Clock()), []
    q.enqueue(job("INC0010101"))
    assert run_once(q, logs.append)
    assert r.hget("incident:INC0010101", "webhook_id") == "msg_INC0010101"
    assert q.stats() == {"ready": 0, "processing": 0, "retry": 0, "dlq": 0, "processed": 1}


def test_flaky_retries_with_exponential_backoff_then_succeeds(r):
    clock, logs = Clock(), []
    q = make(r, clock)
    q.enqueue(job("INC0010103", "flaky"))
    run_once(q, logs.append)                 # attempt 1 fails -> due in 1 s
    assert not run_once(q, logs.append)      # nothing due yet
    clock.t += 1
    run_once(q, logs.append)                 # attempt 2 fails -> due in 2 s
    clock.t += 2
    run_once(q, logs.append)                 # attempt 3 succeeds
    assert [line.split(" -> ")[-1] for line in logs[:2]] == ["retry 1 in 1.0s", "retry 2 in 2.0s"]
    assert logs[2].endswith("stored INC0010103") and q.stats()["processed"] == 1


def test_always_failing_goes_to_dlq_after_max_attempts_and_can_be_replayed(r):
    clock, logs = Clock(), []
    q = make(r, clock)
    q.enqueue(job("INC0010104", "down"))
    for _ in range(5):
        run_once(q, logs.append)
        clock.t += 300
    assert logs[-1].endswith("moved to DLQ (max attempts)")
    dead = q.dlq()
    assert len(dead) == 1 and dead[0]["attempts"] == 5 and "timed out" in dead[0]["last_error"]
    assert q.replay("msg_INC0010104") and q.stats()["dlq"] == 0 and q.stats()["ready"] == 1


def test_permanent_error_skips_retries(r):
    q, logs = make(r, Clock()), []
    q.enqueue({"id": "msg_x", "event": {"type": "incident.deleted", "data": {}}, "attempts": 0})
    run_once(q, logs.append)
    assert "permanent" in logs[0] and q.stats()["dlq"] == 1 and q.stats()["retry"] == 0


def test_full_jitter_stays_within_cap():
    b = Backoff(base=1, cap=300)
    assert all(0 <= b.delay(n) <= min(300, 2 ** (n - 1)) for n in range(1, 15))
