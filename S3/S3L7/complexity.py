"""A practical complexity refresh: the same answer in O(n^2) and in O(n), measured."""
from __future__ import annotations

import random
import time


def duplicates_quadratic(ids: list[str]) -> set[str]:
    dupes = set()
    for i, a in enumerate(ids):            # n * n comparisons
        for b in ids[i + 1:]:
            if a == b:
                dupes.add(a)
    return dupes


def duplicates_linear(ids: list[str]) -> set[str]:
    seen, dupes = set(), set()
    for a in ids:                          # one pass, set lookups are O(1) on average
        if a in seen:
            dupes.add(a)
        seen.add(a)
    return dupes


def measure(n: int) -> tuple[float, float]:
    random.seed(7)
    ids = [f"CUST-{random.randrange(n * 2):06d}" for _ in range(n)]
    t0 = time.perf_counter(); a = duplicates_quadratic(ids); t1 = time.perf_counter()
    b = duplicates_linear(ids); t2 = time.perf_counter()
    assert a == b
    return t1 - t0, t2 - t1


if __name__ == "__main__":
    for n in (1_000, 2_000, 4_000):
        q, l = measure(n)
        print(f"n={n:>5}: O(n^2) {q * 1000:8.1f} ms   O(n) {l * 1000:6.2f} ms")
