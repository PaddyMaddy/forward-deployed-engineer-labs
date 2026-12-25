"""Evaluate the lab's alert conditions against a /metrics page (what Prometheus would do with alerts/rules.yml).

Usage: python check_alerts.py http://127.0.0.1:9464/metrics
"""
from __future__ import annotations

import sys
import urllib.request

import yaml
from prometheus_client.parser import text_string_to_metric_families

THRESHOLDS = {"error_rate": 0.05, "p95_latency_s": 0.5, "cost_usd": 0.008, "quality_mean": 0.85}


def scrape(url: str) -> list:
    return list(text_string_to_metric_families(urllib.request.urlopen(url, timeout=5).read().decode()))


def samples(families, name: str):
    return [s for fam in families for s in fam.samples if s.name == name]


def quantile(q: float, buckets: list[tuple[float, float]]) -> float:
    """Same linear interpolation as PromQL histogram_quantile() over cumulative buckets."""
    buckets = sorted(buckets)
    total = buckets[-1][1]
    if total == 0:
        return 0.0
    rank, prev_le, prev_c = q * total, 0.0, 0.0
    for le, c in buckets:
        if c >= rank:
            return le if le == float("inf") else prev_le + (le - prev_le) * (rank - prev_c) / max(c - prev_c, 1e-12)
        prev_le, prev_c = le, c
    return buckets[-1][0]


def evaluate(families) -> dict:
    count = samples(families, "gen_ai_client_operation_duration_seconds_count")
    errors = sum(s.value for s in count if s.labels.get("error_type"))
    calls = sum(s.value for s in count)
    merged: dict[float, float] = {}
    for s in samples(families, "gen_ai_client_operation_duration_seconds_bucket"):
        if not s.labels.get("error_type"):
            le = float(s.labels["le"])
            merged[le] = merged.get(le, 0.0) + s.value
    q_sum = sum(s.value for s in samples(families, "helpdesk_quality_score_sum"))
    q_cnt = sum(s.value for s in samples(families, "helpdesk_quality_score_count"))
    return {"error_rate": round(errors / calls, 3) if calls else 0.0,
            "p95_latency_s": round(quantile(0.95, list(merged.items())), 3),
            "cost_usd": round(sum(s.value for s in samples(families, "helpdesk_cost_USD_total")), 5),
            "quality_mean": round(q_sum / q_cnt, 3) if q_cnt else 1.0,
            "routes": {s.labels["app_route"]: int(s.value) for s in samples(families, "helpdesk_requests_total")}}


def main(url: str) -> dict:
    m = evaluate(scrape(url))
    print("routes:", m["routes"])
    for key, limit in THRESHOLDS.items():
        bad = m[key] < limit if key == "quality_mean" else m[key] > limit
        print(f"{'FIRING' if bad else 'ok    '}  {key:<14} {m[key]:<9} (threshold {'<' if key == 'quality_mean' else '>'} {limit})")
    return m


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:9464/metrics")
