"""Worker service: takes job ids from Redis, summarizes, stores the result. Run: python -m app.worker"""
from __future__ import annotations

from . import db, queue
from .summarize import summarize


def process_once(r, timeout: int = 5) -> str | None:
    item = r.brpop(queue.QUEUE, timeout=timeout)
    if item is None:
        return None
    job_id = item[1]
    with db.session() as s:
        job = s.get(db.Job, job_id)
        job.summary, job.status = summarize(job.text), "done"
        s.commit()
    return job_id


def main() -> None:
    db.init_db()
    r = queue.client()
    print("worker ready", flush=True)
    while True:
        done = process_once(r)
        if done:
            print(f"done {done}", flush=True)


if __name__ == "__main__":
    main()
