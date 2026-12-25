"""Send steady load to the triage API and report throughput, latency and which pods answered.

  python tools/load.py --url "http://localhost:8888/work?ms=50" --host triage.paddymaddy.local --concurrency 20 --seconds 240
"""
from __future__ import annotations

import argparse
import asyncio
import collections
import statistics
import time

import httpx


async def run(url: str, concurrency: int, seconds: float, transport: httpx.AsyncBaseTransport | None = None,
              headers: dict | None = None) -> dict:
    latencies: list[float] = []
    pods: collections.Counter[str] = collections.Counter()
    errors = 0
    deadline = time.perf_counter() + seconds

    async with httpx.AsyncClient(timeout=10, transport=transport, headers=headers) as client:
        async def worker() -> None:
            nonlocal errors
            while time.perf_counter() < deadline:
                start = time.perf_counter()
                try:
                    r = await client.get(url)
                    r.raise_for_status()
                except httpx.HTTPError:
                    errors += 1
                    continue
                latencies.append((time.perf_counter() - start) * 1000)
                pods[r.json().get("pod", "?")] += 1

        await asyncio.gather(*(worker() for _ in range(concurrency)))
    q = statistics.quantiles(latencies, n=20) if len(latencies) >= 20 else [max(latencies, default=0)] * 19
    return {"requests": len(latencies), "errors": errors, "rps": round(len(latencies) / seconds, 1),
            "p50_ms": round(statistics.median(latencies), 1) if latencies else 0.0, "p95_ms": round(q[18], 1),
            "pods": dict(pods.most_common())}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--host", help="Host header, as in smoke_test.py (the gateway route matches on it)")
    ap.add_argument("--concurrency", type=int, default=10)
    ap.add_argument("--seconds", type=float, default=30)
    a = ap.parse_args()
    r = asyncio.run(run(a.url, a.concurrency, a.seconds, headers={"Host": a.host} if a.host else None))
    print(f"requests {r['requests']}  errors {r['errors']}  {r['rps']} req/s  p50 {r['p50_ms']} ms  p95 {r['p95_ms']} ms")
    for pod, n in r["pods"].items():
        print(f"  {pod:<34} {n}")


if __name__ == "__main__":
    main()
