"""Read k6 summary exports, compare runs, find the capacity of one replica and plan replicas for a peak.

    python analyze.py results/baseline.json results/tuned.json
    python analyze.py --capacity results/stress.json --peak 120 --hit-ratio 0.56
Note: in a --summary-export file, a threshold value of true means the threshold was CROSSED (failed).
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

SLO_P95_MS = 2000


def metrics(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))["metrics"]


def run_summary(m: dict) -> dict:
    d = m.get("http_req_duration{name:answer}", m["http_req_duration"])
    return {"rps": round(m["http_reqs"]["rate"], 1), "p95_ms": round(d["p(95)"]), "avg_ms": round(d["avg"]),
            "failed": m["http_req_failed"]["value"], "cache_hit": round(m.get("answer_cache_hit", {}).get("value", 0.0), 2),
            "slo_met": d["p(95)"] < SLO_P95_MS and m["http_req_failed"]["value"] < 0.01}


def steps(m: dict) -> dict[int, float]:
    out = {}
    for k, v in m.items():
        if k.startswith("http_req_duration{scenario:rps"):
            out[int(k.split("rps")[1].rstrip("}"))] = round(v["p(95)"])
    return dict(sorted(out.items()))


def capacity(step_p95: dict[int, float], slo_ms: int = SLO_P95_MS) -> int:
    """Highest tested arrival rate whose p95 stays inside the SLO."""
    ok = [rate for rate, p95 in step_p95.items() if p95 < slo_ms]
    return max(ok) if ok else 0


def plan(peak_rps: float, per_replica_rps: float, hit_ratio: float, headroom: float = 0.7, minimum: int = 2) -> dict:
    """Replicas for a peak: only cache misses reach the model; run each replica at 70% of its tested capacity."""
    misses = peak_rps * (1 - hit_ratio)
    replicas = max(minimum, math.ceil(misses / (per_replica_rps * headroom)))
    return {"peak_rps": peak_rps, "miss_rps": round(misses, 1), "per_replica_rps": per_replica_rps,
            "replicas": replicas, "in_flight_at_peak": round(misses * 0.30, 1)}   # Little's law: L = lambda * W (W = 0.30 s)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="*")
    ap.add_argument("--capacity")
    ap.add_argument("--peak", type=float, default=120)
    ap.add_argument("--hit-ratio", type=float, default=0.56)
    a = ap.parse_args()
    if a.runs:
        print(f"{'run':<14}{'req/s':>7}{'p95 ms':>9}{'avg ms':>9}{'failed':>8}{'cache':>7}  SLO (p95<2s, <1% errors)")
        for r in a.runs:
            s = run_summary(metrics(r))
            print(f"{Path(r).stem:<14}{s['rps']:>7}{s['p95_ms']:>9}{s['avg_ms']:>9}{s['failed']:>8.1%}{s['cache_hit']:>7.0%}  {'met' if s['slo_met'] else 'MISSED'}")
    if a.capacity:
        st = steps(metrics(a.capacity))
        for rate, p95 in st.items():
            print(f"  {rate:>3} req/s -> p95 {p95:>5} ms  {'ok' if p95 < SLO_P95_MS else 'BREAKS the SLO'}")
        cap = capacity(st)
        p = plan(a.peak, cap, a.hit_ratio)
        print(f"capacity of one replica (cache misses): {cap} req/s")
        print(f"plan for a {p['peak_rps']:.0f} req/s peak at {a.hit_ratio:.0%} cache hits: {p['miss_rps']} req/s reach the model -> "
              f"{p['replicas']} replicas (70% headroom rule, minimum 2); about {p['in_flight_at_peak']} requests in flight")


if __name__ == "__main__":
    main()
