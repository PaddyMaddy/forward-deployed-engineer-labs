import asyncio
import itertools

import httpx

import load


def test_load_counts_requests_latency_and_pods():
    pods = itertools.cycle(["triage-api-a", "triage-api-b"])

    def handler(request):
        return httpx.Response(200, json={"pod": next(pods), "loops": 1})

    r = asyncio.run(load.run("http://triage.test/work?ms=5", 4, 0.3, transport=httpx.MockTransport(handler)))
    assert r["requests"] > 10 and r["errors"] == 0
    assert set(r["pods"]) == {"triage-api-a", "triage-api-b"}


def test_errors_are_counted_not_raised():
    r = asyncio.run(load.run("http://triage.test/work", 2, 0.2, transport=httpx.MockTransport(lambda req: httpx.Response(503))))
    assert r["requests"] == 0 and r["errors"] > 0
