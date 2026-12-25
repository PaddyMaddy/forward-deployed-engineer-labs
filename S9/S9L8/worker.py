"""Report worker: takes jobs from the Redis queue and builds CSV reports, reporting progress as it goes.

    REDIS_URL=redis://127.0.0.1:6379/0 python worker.py

Run as many workers as you need (BRPOP hands each job to exactly one of them). A job that fails 3 times is moved
to the dead-letter list jobs:dead for a human to look at. For bigger systems the same pattern comes ready-made in
task queues such as Celery, RQ, Dramatiq or arq.
"""
from __future__ import annotations

import csv
import io
import json
import signal
import time

from app.store import DEAD, QUEUE, connect

TICKETS = [(1000 + i, ["network", "access", "hardware", "payroll"][i % 4], f"P{1 + i % 4}", ["open", "resolved"][i % 2])
           for i in range(1, 121)]
running = True


def build_report(params: dict, progress) -> str:
    rows = [t for t in TICKETS if params.get("status") in (None, t[3])]
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["ticket_id", "category", "priority", "status"])
    for i, row in enumerate(rows, 1):
        w.writerow(row)
        if i % 15 == 0 or i == len(rows):
            progress(round(100 * i / len(rows)))
            time.sleep(float(params.get("step_delay_s", 0.05)))      # stands in for slow queries
    if params.get("fail"):
        raise RuntimeError("report source unavailable")
    return out.getvalue()


def handle(r, job_id: str) -> str:
    key = f"job:{job_id}"
    job = r.hgetall(key)
    attempts = r.hincrby(key, "attempts", 1)
    r.hset(key, mapping={"status": "running"})
    try:
        csv_text = build_report(json.loads(job["params"]), lambda p: r.hset(key, "progress", p))
    except Exception as e:                                      # noqa: BLE001 - any failure is recorded on the job
        if attempts >= 3:
            r.hset(key, mapping={"status": "failed", "error": str(e)})
            r.lpush(DEAD, job_id)
            return "failed"
        r.hset(key, mapping={"status": "queued", "error": str(e)})
        r.lpush(QUEUE, job_id)                                  # retry later
        return "retry"
    r.set(f"report:{job_id}", csv_text, ex=24 * 3600)
    r.hset(key, mapping={"status": "done", "progress": 100, "rows": csv_text.count("\n") - 1})
    return "done"


def main() -> None:
    r = connect()
    signal.signal(signal.SIGTERM, lambda *_: globals().update(running=False))   # finish the current job, then stop
    print("worker ready", flush=True)
    while running:
        item = r.brpop([QUEUE], timeout=1)
        if item:
            print(f"job {item[1]}: {handle(r, item[1])}", flush=True)


if __name__ == "__main__":
    main()
