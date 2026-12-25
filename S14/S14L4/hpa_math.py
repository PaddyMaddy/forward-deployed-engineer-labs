"""What will the HPA do? A small, documented model of the autoscaling/v2 algorithm, driven by k8s/04-hpa.yaml.

  desired = ceil(currentReplicas * currentUtilization / targetUtilization)   (no change while the ratio is within 10 % of 1.0)
  then the scale-up policies (per 15 s sync), the scale-down stabilization window and policy, then min / max replicas.

Simplifications (say so when you show it): one CPU metric, every pod ready, a 15 s sync period, metrics available at once,
and each pod can use at most 1 CPU (one uvicorn worker). Use it to choose requests, targets and limits before a load test.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import yaml

HERE = Path(__file__).parent


def load_hpa(path: Path = HERE / "k8s" / "04-hpa.yaml") -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))["spec"]


def raw_desired(current: int, utilization: float, target: float, tolerance: float = 0.1) -> int:
    ratio = utilization / target
    if abs(ratio - 1.0) <= tolerance:
        return current
    return math.ceil(current * ratio)


def up_limit(current: int, policies: list[dict], select: str = "Max") -> int:
    limits = [current + (math.ceil(current * p["value"] / 100) if p["type"] == "Percent" else p["value"]) for p in policies]
    return max(limits) if select == "Max" else min(limits)


def simulate(spec: dict, load, request_millicores: int, start: int, seconds: int, step: int = 15, per_pod_max: int = 1000):
    target = spec["metrics"][0]["resource"]["target"]["averageUtilization"]
    lo, hi = spec.get("minReplicas", 1), spec["maxReplicas"]
    up = spec.get("behavior", {}).get("scaleUp", {})
    down = spec.get("behavior", {}).get("scaleDown", {})
    window = down.get("stabilizationWindowSeconds", 300)
    dpol = (down.get("policies") or [{"type": "Percent", "value": 100, "periodSeconds": 15}])[0]
    replicas, recs, sizes, rows = start, [], [], []
    for t in range(0, seconds + 1, step):
        demand = load(t) * 1000                                    # millicores of work wanted
        per_pod = min(demand / replicas, per_pod_max)
        util = round(per_pod / request_millicores * 100)
        rec = max(lo, min(hi, raw_desired(replicas, util, target)))
        recs.append((t, rec))
        sizes.append((t, replicas))
        new = replicas
        if rec > replicas:
            new = min(rec, up_limit(replicas, up.get("policies", [{"type": "Percent", "value": 100}, {"type": "Pods", "value": 4}]),
                                    up.get("selectPolicy", "Max")))
        elif rec < replicas:
            stable = max(r for tt, r in recs if tt > t - window)    # highest recommendation inside the window
            period_start = max(s for tt, s in sizes if tt > t - dpol["periodSeconds"])
            floor = (math.ceil(period_start * (1 - dpol["value"] / 100)) if dpol["type"] == "Percent" else period_start - dpol["value"])
            new = max(stable, floor, lo)
        rows.append((t, demand, util, rec, replicas, min(new, hi)))
        replicas = min(new, hi)
    return rows


def demo_load(t: int) -> float:
    """CPU cores of work: idle, then the load test from 60 s to 360 s, then idle again."""
    return 0.9 if 60 <= t < 360 else 0.02


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--request", type=int, default=200, help="cpu request per pod in millicores (02-deployment.yaml)")
    ap.add_argument("--seconds", type=int, default=720)
    a = ap.parse_args()
    spec = load_hpa()
    print(f"target {spec['metrics'][0]['resource']['target']['averageUtilization']}% of a {a.request}m request, "
          f"replicas {spec['minReplicas']}-{spec['maxReplicas']}, scale-down window {spec['behavior']['scaleDown']['stabilizationWindowSeconds']} s")
    print(f"{'time':>5} {'load':>7} {'cpu/pod':>8} {'wants':>6} {'replicas':>9}")
    last = None
    for t, demand, util, rec, before, after in simulate(spec, demo_load, a.request, spec["minReplicas"], a.seconds):
        change = f"{before} -> {after}" if after != before else f"{after}"
        if t % 60 == 0 or after != before:
            line = f"{t:>4}s {demand:>6.0f}m {util:>7}% {rec:>6} {change:>9}"
            if line != last:
                print(line)
            last = line


if __name__ == "__main__":
    main()
