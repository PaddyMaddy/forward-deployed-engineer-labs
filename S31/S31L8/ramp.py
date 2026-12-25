"""Traffic shifting policy: move users to the new service in steps, only while the parallel run stays green.
Pure function, unit-tested; the result is written to config/routes.json (the strangler gateway reads it)."""
from __future__ import annotations

import json
from pathlib import Path

STEPS = [0, 5, 25, 50, 100]


def p95(values: list[float]) -> float:
    v = sorted(values)
    return v[int(0.95 * (len(v) - 1))] if v else 0.0


def decide(stats: dict, current: int, min_samples: int = 200, min_match: float = 99.9, max_latency_ratio: float = 1.2) -> tuple[int, str]:
    n = stats["compared"]
    if stats["new_errors"] > 0 or (n and stats["match"] / n * 100 < 99.0):
        return 0, f"ROLLBACK: {stats['new_errors']} errors, match {stats['match']}/{n}"
    if n < min_samples:
        return current, f"HOLD: only {n} comparisons (need {min_samples})"
    rate = stats["match"] / n * 100
    if rate < min_match:
        return current, f"HOLD: match rate {rate:.2f}% < {min_match}%"
    ratio = p95(stats["new_ms"]) / max(p95(stats["legacy_ms"]), 0.001)
    if ratio > max_latency_ratio:
        return current, f"HOLD: new p95 latency is {ratio:.1f}x legacy"
    nxt = next((s for s in STEPS if s > current), 100)
    return nxt, f"ADVANCE to {nxt}%: match {rate:.2f}% over {n}, p95 ratio {ratio:.2f}"


def apply(percent: int, routes_file: Path, flag: str = "invoices-new-service") -> None:
    cfg = json.loads(routes_file.read_text())
    cfg["flags"][flag]["percent"] = percent
    routes_file.write_text(json.dumps(cfg, indent=2))
