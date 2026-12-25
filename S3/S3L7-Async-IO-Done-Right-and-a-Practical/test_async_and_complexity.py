import asyncio
import time

import async_calls
from complexity import duplicates_linear, duplicates_quadratic


def test_concurrent_is_faster_and_keeps_order():
    ids = list(range(1, 11))
    t0 = time.perf_counter()
    res = asyncio.run(async_calls.concurrent(ids, max_in_flight=5))
    took = time.perf_counter() - t0
    assert [r["n"] for r in res] == ids
    assert took < 2 * async_calls.SLOW_SECONDS + 0.5     # two waves of 5, not ten in a row


def test_failures_do_not_cancel_the_rest():
    res = {r["n"]: r for r in asyncio.run(async_calls.concurrent([12, 13, 99]))}
    assert res[12]["ok"] and res[13]["error"] == "HTTPStatusError" and res[99]["error"] == "TimeoutError"


def test_both_duplicate_finders_agree():
    ids = ["a", "b", "a", "c", "b", "b"]
    assert duplicates_linear(ids) == duplicates_quadratic(ids) == {"a", "b"}
