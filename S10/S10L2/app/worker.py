"""Worker: promote due retries, take one job, run it, then ack / retry with backoff / dead-letter.

Run:  python -m app.worker            (loop, real Redis from REDIS_URL)
      python -m app.worker --drain    (run until the queue is empty, then exit)
"""
from __future__ import annotations

import argparse
import time

from .handlers import PermanentError, TransientError, handle
from .queue import JobQueue
from .store import make_redis


def run_once(q: JobQueue, log=print) -> bool:
    q.promote_due()
    got = q.pop()
    if not got:
        return False
    raw, job = got
    try:
        log(f"[worker] {job['id']} attempt {job.get('attempts', 0) + 1}: {handle(q.r, job)}")
    except TransientError as e:
        log(f"[worker] {job['id']} attempt {job.get('attempts', 0) + 1} failed: {e} -> {q.retry_or_dead(job, str(e))}")
    except PermanentError as e:
        log(f"[worker] {job['id']} rejected: {e} -> {q.dead(job, str(e))}")
    finally:
        q.ack(raw)
    return True


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--drain", action="store_true", help="exit when nothing is ready or scheduled")
    a = ap.parse_args()
    q = JobQueue(make_redis())
    print("[worker] started", flush=True)
    while True:
        if not run_once(q, log=lambda m: print(m, flush=True)):
            if a.drain and q.r.zcard("wh:retry") == 0:
                print("[worker] queue empty", flush=True)
                return
            time.sleep(0.5)


if __name__ == "__main__":
    main()
