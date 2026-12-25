"""Redis connection and the job model shared by the API and the worker."""
from __future__ import annotations

import json
import os
import uuid

import redis

QUEUE, DEAD = "jobs:reports", "jobs:dead"


def connect() -> redis.Redis:
    return redis.Redis.from_url(os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0"), decode_responses=True)


def enqueue(r: redis.Redis, kind: str, params: dict) -> str:
    job_id = uuid.uuid4().hex[:12]
    r.hset(f"job:{job_id}", mapping={"id": job_id, "kind": kind, "params": json.dumps(params), "status": "queued",
                                     "progress": 0, "attempts": 0})
    r.expire(f"job:{job_id}", 24 * 3600)
    r.lpush(QUEUE, job_id)
    return job_id


def get_job(r: redis.Redis, job_id: str) -> dict | None:
    job = r.hgetall(f"job:{job_id}")
    return job or None
