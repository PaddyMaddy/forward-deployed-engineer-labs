"""One async Redis client for the app: REDIS_URL for a real server, otherwise fakeredis (in memory, same API)."""
from __future__ import annotations

import os

_client = None


def get_redis():
    global _client
    if _client is None:
        if os.getenv("REDIS_URL"):
            import redis.asyncio as redis
            _client = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
        else:
            import fakeredis
            _client = fakeredis.FakeAsyncRedis(decode_responses=True)
    return _client


def reset() -> None:
    global _client
    _client = None
