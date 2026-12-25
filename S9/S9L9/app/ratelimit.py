"""Sliding-window rate limit in Redis: one sorted set per client, scores are request times.

All steps run in one MULTI/EXEC transaction, so several API instances share the same counters safely."""
from __future__ import annotations

import time
import uuid

from fastapi import HTTPException, Request, Response


class RateLimit:
    def __init__(self, limit: int, window_s: int, name: str):
        self.limit, self.window, self.name = limit, window_s, name

    async def __call__(self, request: Request, response: Response) -> None:
        from app.redis_client import get_redis
        r = get_redis()
        client = getattr(request.state, "principal", None) or (request.client.host if request.client else "anonymous")
        key, now = f"rl:{self.name}:{client}", time.time()
        async with r.pipeline(transaction=True) as p:
            p.zremrangebyscore(key, 0, now - self.window)          # forget requests outside the window
            p.zadd(key, {f"{now}:{uuid.uuid4().hex[:6]}": now})
            p.zcard(key)
            p.expire(key, self.window)
            _, _, count, _ = await p.execute()
        remaining = max(0, self.limit - count)
        headers = {"RateLimit-Limit": str(self.limit), "RateLimit-Remaining": str(remaining)}
        if count > self.limit:
            oldest = await r.zrange(key, 0, 0, withscores=True)
            retry = max(1, int(oldest[0][1] + self.window - now) + 1) if oldest else self.window
            raise HTTPException(429, "Too many requests", headers={**headers, "Retry-After": str(retry)})
        response.headers.update(headers)
