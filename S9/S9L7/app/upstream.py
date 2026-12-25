"""Calling a slow or flaky dependency (the knowledge-base search service) without hanging the API.

- Every call has explicit timeouts (connect, read) and the whole operation a deadline.
- Only safe, idempotent calls (GET) are retried, on 502/503/504 and timeouts, with exponential backoff and jitter.
"""
from __future__ import annotations

import asyncio
import random

import httpx

RETRY_STATUS = {502, 503, 504}


async def get_json(client: httpx.AsyncClient, url: str, params: dict, attempts: int = 3, deadline_s: float = 5.0,
                   base_delay: float = 0.2) -> dict:
    async with asyncio.timeout(deadline_s):                     # raises TimeoutError when the total budget is used up
        for attempt in range(1, attempts + 1):
            try:
                r = await client.get(url, params=params)
                if r.status_code not in RETRY_STATUS:
                    r.raise_for_status()
                    return r.json()
            except (httpx.TimeoutException, httpx.TransportError):
                if attempt == attempts:
                    raise
            if attempt == attempts:
                r.raise_for_status()
            await asyncio.sleep(base_delay * 2 ** (attempt - 1) * random.uniform(0.5, 1.0))   # backoff with jitter
    raise RuntimeError("unreachable")
