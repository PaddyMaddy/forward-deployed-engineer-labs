"""Redis patterns for an API: cache-aside with TTL, invalidation on write, a lock against stampedes,
a fixed-window rate counter and a session hash."""
from __future__ import annotations

import json
import time
from collections.abc import Callable


class ReportCache:
    def __init__(self, r, ttl: int = 60):
        self.r, self.ttl = r, ttl
        self.hits = self.misses = 0

    def get_or_compute(self, key: str, compute: Callable[[], dict]) -> dict:
        cached = self.r.get(key)
        if cached is not None:
            self.hits += 1
            return json.loads(cached)
        self.misses += 1
        lock = f"lock:{key}"
        if self.r.set(lock, "1", nx=True, ex=10):          # only one caller recomputes (stampede protection)
            try:
                value = compute()
                self.r.set(key, json.dumps(value), ex=self.ttl)
                return value
            finally:
                self.r.delete(lock)
        for _ in range(50):                                  # someone else is computing: wait briefly for it
            time.sleep(0.02)
            if (cached := self.r.get(key)) is not None:
                return json.loads(cached)
        return compute()

    def invalidate(self, key: str) -> None:
        self.r.delete(key)                                   # call after every write that changes the report


def allow_request(r, client: str, limit: int = 5, window: int = 60) -> bool:
    """Fixed-window counter: INCR the counter for this minute; the first INCR also sets the expiry."""
    key = f"rate:{client}:{int(time.time() // window)}"
    n = r.incr(key)
    if n == 1:
        r.expire(key, window)
    return n <= limit


def save_session(r, sid: str, user: str, ttl: int = 1800) -> dict:
    r.hset(f"session:{sid}", mapping={"user": user, "role": "agent"})
    r.expire(f"session:{sid}", ttl)
    return r.hgetall(f"session:{sid}")
