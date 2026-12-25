"""Redis connection. REDIS_URL=redis://localhost:6379/0 for a real Redis; memory:// for an in-process fake (practice only)."""
from __future__ import annotations

import os

import redis

_memory: redis.Redis | None = None


def make_redis(url: str | None = None) -> redis.Redis:
    global _memory
    url = url or os.getenv("REDIS_URL", "redis://localhost:6379/0")
    if url.startswith("memory://"):
        if _memory is None:
            import fakeredis  # only needed for the no-server practice mode

            _memory = fakeredis.FakeRedis(decode_responses=True)
        return _memory
    return redis.Redis.from_url(url, decode_responses=True)
