"""Health checks for the answer service, run before and after a recovery.

    python doctor.py                 # uses service.env in this folder
    python doctor.py --requests 60
Checks: 1 index readable and complete, 2 resilience settings, 3 cache works, 4 SLO under load
(< 1% errors and p95 < 2 s with 16 concurrent users while the model provider fails 8% of calls).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import random
import statistics
import time
from pathlib import Path

import httpx

from envfile import read_env

HERE = Path(__file__).parent
QUESTIONS = json.loads((HERE / "k6" / "questions.json").read_text(encoding="utf-8"))


def check_index(env: dict) -> tuple[bool, str]:
    try:
        lines = (HERE / env["KB_PATH"]).read_text(encoding="utf-8").splitlines()
        kb = [json.loads(l) for l in lines if l.strip()]                   # one article per line (JSON Lines)
        ok = len(kb) >= 6 and all({"id", "title", "text"} <= set(d) for d in kb)
        return ok, f"{len(kb)} articles"
    except (OSError, ValueError) as e:
        return False, f"index unreadable: {type(e).__name__}"


def check_settings(env: dict) -> tuple[bool, str]:
    problems = []
    if int(env.get("CACHE_TTL", "0")) <= 0:
        problems.append("CACHE_TTL=0 disables the cache")
    if int(env.get("MAX_CONCURRENCY", "1")) < 8:
        problems.append(f"MAX_CONCURRENCY={env.get('MAX_CONCURRENCY')} queues requests")
    if not env.get("FALLBACK_MODEL") and int(env.get("RETRIES", "0")) == 0:
        problems.append("no retry and no fallback model for provider errors")
    return not problems, "; ".join(problems) or "cache on, concurrency ok, fallback configured"


def settings(env: dict):
    import os
    os.environ.update({**env, "KB_PATH": str(HERE / env["KB_PATH"])})      # works from any folder
    import app as service
    return service.create_app(service.Settings())


async def check_cache(env: dict) -> tuple[bool, str]:
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=settings(env)), base_url="http://doctor") as c:
        q = {"question": "How do I reset my VPN profile?"}
        await c.post("/answer", json=q)
        second = (await c.post("/answer", json=q)).json()
    return bool(second.get("cached")), "second identical question served from cache" if second.get("cached") else "no cache hit"


async def check_load(env: dict, n: int, users: int = 16) -> tuple[bool, str]:
    rng = random.Random(9)
    qs = [rng.choice(QUESTIONS) if rng.random() < 0.6 else f"{rng.choice(QUESTIONS)} (ticket PM-{i})" for i in range(n)]
    lat, codes, sem = [], [], asyncio.Semaphore(users)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=settings(env)), base_url="http://doctor", timeout=60) as c:
        async def one(q):
            async with sem:
                t = time.perf_counter()
                r = await c.post("/answer", json={"question": q})
                lat.append(time.perf_counter() - t); codes.append(r.status_code)
        await asyncio.gather(*(one(q) for q in qs))
    err = sum(c >= 500 for c in codes) / n
    p95 = statistics.quantiles(lat, n=20)[18]
    return err < 0.01 and p95 < 2.0, f"{n} requests: errors {err:.1%}, p95 {p95:.2f} s"


def run(n: int = 60, env_path: Path = HERE / "service.env") -> dict[str, bool]:
    env = read_env(env_path)
    results = {}
    for name, fn in [("index", check_index), ("settings", check_settings)]:
        ok, msg = fn(env); results[name] = ok
        print(f"{'PASS' if ok else 'FAIL'}  {name:<9} {msg}")
    if not results["index"]:
        print("SKIP  cache, load: fix the index first (restore_index.py)")
        return results | {"cache": False, "load": False}
    for name, coro in [("cache", check_cache(env)), ("load", check_load(env, n))]:
        ok, msg = asyncio.run(coro); results[name] = ok
        print(f"{'PASS' if ok else 'FAIL'}  {name:<9} {msg}")
    print("HEALTHY" if all(results.values()) else "NOT HEALTHY")
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--requests", type=int, default=60)
    raise SystemExit(0 if all(run(ap.parse_args().requests).values()) else 1)
