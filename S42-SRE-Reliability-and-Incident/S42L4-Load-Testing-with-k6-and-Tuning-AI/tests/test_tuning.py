import asyncio
from pathlib import Path

import httpx

from analyze import capacity, metrics, plan, run_summary, steps
from app import Settings, create_app

SAMPLES = Path(__file__).parent.parent / "results-sample"


def test_k6_samples_show_the_tuning_effect():
    base, tuned = run_summary(metrics(SAMPLES / "baseline.json")), run_summary(metrics(SAMPLES / "tuned.json"))
    assert not base["slo_met"] and tuned["slo_met"]
    assert tuned["p95_ms"] < base["p95_ms"] / 5 and tuned["cache_hit"] > 0.4


def test_capacity_and_plan():
    st = steps(metrics(SAMPLES / "stress.json"))
    assert list(st) == [10, 20, 30, 40] and capacity(st) == 30
    assert plan(120, 30, 0.56)["replicas"] == 3
    assert plan(10, 30, 0.56)["replicas"] == 2          # never fewer than 2 for availability


def test_memory_cache_serves_repeats():
    async def go():
        app = create_app(Settings(cache="memory", small_ms=1, model="small"))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
            a = (await c.post("/answer", json={"question": "Reset my VPN profile"})).json()
            b = (await c.post("/answer", json={"question": "reset VPN profile my"})).json()   # same words, other order
        return a, b
    a, b = asyncio.run(go())
    assert a["cached"] is False and b["cached"] is True and a["answer"] == b["answer"]


def test_cache_ttl_zero_means_no_cache():
    async def go():
        app = create_app(Settings(cache="memory", cache_ttl=0, small_ms=1, model="small"))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
            await c.post("/answer", json={"question": "Reset my VPN profile"})
            return (await c.post("/answer", json={"question": "Reset my VPN profile"})).json()
    assert asyncio.run(go())["cached"] is False
