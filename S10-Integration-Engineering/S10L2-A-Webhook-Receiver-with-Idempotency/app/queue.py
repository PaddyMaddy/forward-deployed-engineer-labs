"""A small reliable job queue on Redis.

wh:ready       list        jobs waiting to run
wh:processing  list        jobs a worker has taken (LMOVE), removed on ack; survives a worker crash
wh:retry       sorted set  jobs waiting for their next attempt, score = when they are due (epoch seconds)
wh:dlq         list        dead-letter queue: jobs that failed for good, kept for inspection and replay
wh:seen:<id>   string      idempotency keys (webhook-id), expire after 24 hours
"""
from __future__ import annotations

import json
import random
import time
from dataclasses import dataclass

READY, PROCESSING, RETRY, DLQ, SEEN = "wh:ready", "wh:processing", "wh:retry", "wh:dlq", "wh:seen:"


@dataclass
class Backoff:
    base: float = 1.0          # seconds before the first retry (upper bound)
    cap: float = 300.0         # never wait longer than 5 minutes
    max_attempts: int = 5      # after this many failures the job goes to the DLQ

    def delay(self, attempt: int, rnd=random.random) -> float:
        """Exponential backoff with full jitter: random between 0 and min(cap, base * 2^(attempt-1))."""
        return rnd() * min(self.cap, self.base * 2 ** (attempt - 1))


class JobQueue:
    def __init__(self, r, backoff: Backoff | None = None, clock=time.time, rnd=random.random):
        self.r, self.backoff, self.clock, self.rnd = r, backoff or Backoff(), clock, rnd

    # ---- receiving side
    def mark_seen(self, webhook_id: str, ttl: int = 86_400) -> bool:
        """True the first time an id is seen (SET NX is atomic, so two parallel requests cannot both win)."""
        return bool(self.r.set(SEEN + webhook_id, "1", nx=True, ex=ttl))

    def forget(self, webhook_id: str) -> None:
        self.r.delete(SEEN + webhook_id)

    def enqueue(self, job: dict) -> None:
        self.r.lpush(READY, json.dumps(job))

    # ---- worker side
    def promote_due(self) -> int:
        moved = 0
        for item in self.r.zrangebyscore(RETRY, 0, self.clock()):
            if self.r.zrem(RETRY, item):          # only one worker wins the zrem
                self.r.lpush(READY, item)
                moved += 1
        return moved

    def pop(self) -> tuple[str, dict] | None:
        raw = self.r.lmove(READY, PROCESSING, "RIGHT", "LEFT")
        return (raw, json.loads(raw)) if raw else None

    def ack(self, raw: str) -> None:
        self.r.lrem(PROCESSING, 1, raw)

    def retry_or_dead(self, job: dict, error: str) -> str:
        job = {**job, "attempts": job.get("attempts", 0) + 1, "last_error": error}
        if job["attempts"] >= self.backoff.max_attempts:
            self.r.lpush(DLQ, json.dumps(job))
            return "moved to DLQ (max attempts)"
        delay = self.backoff.delay(job["attempts"], self.rnd)
        self.r.zadd(RETRY, {json.dumps(job): self.clock() + delay})
        return f"retry {job['attempts']} in {delay:.1f}s"

    def dead(self, job: dict, error: str) -> str:
        self.r.lpush(DLQ, json.dumps({**job, "attempts": job.get("attempts", 0) + 1, "last_error": error}))
        return "moved to DLQ (permanent error)"

    # ---- operations
    def dlq(self) -> list[dict]:
        return [json.loads(x) for x in self.r.lrange(DLQ, 0, -1)]

    def replay(self, webhook_id: str) -> bool:
        for raw in self.r.lrange(DLQ, 0, -1):
            job = json.loads(raw)
            if job["id"] == webhook_id and self.r.lrem(DLQ, 1, raw):
                self.enqueue({"id": job["id"], "event": job["event"], "attempts": 0, "replayed": True})
                return True
        return False

    def stats(self) -> dict[str, int]:
        return {"ready": self.r.llen(READY), "processing": self.r.llen(PROCESSING), "retry": self.r.zcard(RETRY),
                "dlq": self.r.llen(DLQ), "processed": int(self.r.get("stats:processed") or 0)}
