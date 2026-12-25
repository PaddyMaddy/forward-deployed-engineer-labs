"""Async I/O done right: many slow calls at once, with a concurrency limit, timeouts and partial failure handling."""
from __future__ import annotations

import asyncio
import time

import httpx

SLOW_SECONDS = 0.5


async def fake_service(request: httpx.Request) -> httpx.Response:
    """Stands in for a slow enterprise API (0.5 s per call); /ticket/13 always fails, /ticket/99 hangs."""
    n = int(request.url.path.rsplit("/", 1)[-1])
    await asyncio.sleep(10 if n == 99 else SLOW_SECONDS)
    if n == 13:
        return httpx.Response(503, json={"error": "upstream busy"})
    return httpx.Response(200, json={"number": f"INC00100{n:02d}", "state": "open"})


def client() -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.MockTransport(fake_service), base_url="https://sn.example.com")


async def fetch_one(c: httpx.AsyncClient, n: int, limit: asyncio.Semaphore) -> dict:
    async with limit:                                   # at most N calls in flight
        try:
            async with asyncio.timeout(2):              # Python 3.11+: per-call deadline
                r = await c.get(f"/ticket/{n}")
            r.raise_for_status()
            return {"n": n, "ok": True, "data": r.json()}
        except (httpx.HTTPStatusError, TimeoutError) as e:
            return {"n": n, "ok": False, "error": type(e).__name__}


async def sequential(ids: list[int]) -> list[dict]:
    limit = asyncio.Semaphore(1)
    async with client() as c:
        return [await fetch_one(c, n, limit) for n in ids]


async def concurrent(ids: list[int], max_in_flight: int = 5) -> list[dict]:
    limit = asyncio.Semaphore(max_in_flight)
    async with client() as c:
        async with asyncio.TaskGroup() as tg:           # Python 3.11+: structured concurrency
            tasks = [tg.create_task(fetch_one(c, n, limit)) for n in ids]
    return [t.result() for t in tasks]


def main() -> None:
    ids = list(range(1, 11))
    for name, fn in (("sequential", sequential), ("concurrent", concurrent)):
        t0 = time.perf_counter()
        res = asyncio.run(fn(ids))
        print(f"{name:<11} {len(res)} calls in {time.perf_counter() - t0:.2f} s, ok={sum(r['ok'] for r in res)}")
    res = asyncio.run(concurrent([12, 13, 99]))
    print("partial failure:", [(r["n"], r["ok"], r.get("error")) for r in res])


if __name__ == "__main__":
    main()
