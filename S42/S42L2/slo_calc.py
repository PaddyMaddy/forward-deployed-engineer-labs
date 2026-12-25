"""Error-budget and burn-rate maths for the SLOs in slo.yaml, plus a Prometheus text-format reader.

    python slo_calc.py budget                    # what 99.5% over 30 days allows
    python slo_calc.py scrape http://127.0.0.1:9931/metrics   # SLIs from a live /metrics page
"""
from __future__ import annotations

import sys
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import yaml

HERE = Path(__file__).parent
WINDOW_MINUTES = {"5m": 5, "30m": 30, "1h": 60, "6h": 360, "3d": 4320}


def load(path: Path = HERE / "slo.yaml") -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


@dataclass
class Budget:
    objective: float
    window_days: int

    @property
    def error_budget(self) -> float:            # fraction of requests allowed to be bad
        return round(1 - self.objective, 10)

    @property
    def budget_minutes(self) -> float:          # the same budget as full-outage minutes
        return self.window_days * 24 * 60 * self.error_budget

    def allowed_bad(self, total_requests: int) -> int:
        return int(total_requests * self.error_budget)

    def burn_rate(self, error_ratio: float) -> float:
        return error_ratio / self.error_budget

    def remaining(self, good: int, total: int) -> float:
        """Share of the error budget still unspent (1.0 = untouched, negative = SLO breached)."""
        if total == 0:
            return 1.0
        return 1 - ((total - good) / total) / self.error_budget


def burn_threshold_check(rule: dict, window_days: int) -> float:
    """Budget spent if the burn rate lasts the whole long window: burn_rate * long / SLO window."""
    return rule["burn_rate"] * WINDOW_MINUTES[rule["long"]] / (window_days * 24 * 60)


def parse_prometheus(text: str) -> dict[tuple, float]:
    """Read Prometheus text format into {(metric, (label pairs)): value}."""
    out = {}
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        name_labels, value = line.rsplit(" ", 1)
        if "{" in name_labels:
            name, raw = name_labels.split("{", 1)
            labels = tuple(sorted(tuple(p.split("=", 1)) for p in raw.rstrip("}").replace('"', "").split(",") if p))
        else:
            name, labels = name_labels, ()
        out[(name, labels)] = float(value)
    return out


def slis(metrics: dict[tuple, float], route: str = "/answer", le: str = "2.0") -> dict:
    total = sum(v for (n, l), v in metrics.items() if n == "http_requests_total" and ("route", route) in l)
    bad = sum(v for (n, l), v in metrics.items() if n == "http_requests_total" and ("route", route) in l
              and dict(l).get("code", "").startswith("5"))
    fast = sum(v for (n, l), v in metrics.items() if n == "http_request_duration_seconds_bucket" and ("route", route) in l and ("le", le) in l)
    return {"total": int(total), "bad": int(bad), "availability": (total - bad) / total if total else 1.0,
            "under_2s": fast / total if total else 1.0}


def main(argv: list[str]) -> None:
    cfg = load()
    if argv[:1] == ["scrape"]:
        text = urllib.request.urlopen(argv[1], timeout=5).read().decode()
        s = slis(parse_prometheus(text))
        b = Budget(cfg["slos"][0]["objective"], cfg["window_days"])
        print(f"requests={s['total']} bad={s['bad']} availability={s['availability']:.4%} under_2s={s['under_2s']:.2%}")
        burn = b.burn_rate(1 - s['availability'])
        days = cfg["window_days"] / burn if burn else float("inf")
        print(f"burn rate now={burn:.1f}x -> at this rate the {cfg['window_days']}-day error budget is gone in {days:.1f} days")
        return
    for slo in cfg["slos"]:
        b = Budget(slo["objective"], cfg["window_days"])
        print(f"{slo['name']}: objective {slo['objective']:.1%} over {cfg['window_days']} days -> error budget {b.error_budget:.2%}"
              f" = {b.budget_minutes:.0f} min of full outage = {b.allowed_bad(1_000_000):,} bad answers per million")
    for rule in cfg["alerting"]:
        print(f"{rule['severity']:6} burn {rule['burn_rate']:>4}x over {rule['long']:>3} (and {rule['short']:>3}) -> "
              f"{burn_threshold_check(rule, cfg['window_days']):.0%} of the monthly budget gone when it fires")


if __name__ == "__main__":
    main(sys.argv[1:])
