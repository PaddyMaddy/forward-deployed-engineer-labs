"""SLO report from a day of 5-minute request counts: SLI, error budget used and which burn-rate alerts would have fired.

python scripts/slo_report.py data/requests-sample.csv
"""
from __future__ import annotations

import csv
import sys

OBJECTIVE = 0.995
BUDGET = 1 - OBJECTIVE
WINDOWS = {"page": (14.4, 12, 1), "ticket": (6.0, 72, 6)}      # (burn rate, long window, short window) in 5-minute rows


def load(path: str) -> list[dict]:
    return [{k: int(v) for k, v in r.items()} for r in csv.DictReader(open(path, encoding="utf-8"))]


def ratio(rows: list[dict]) -> float:
    req = sum(r["requests"] for r in rows)
    return sum(r["errors_5xx"] for r in rows) / req if req else 0.0


def alerts(rows: list[dict]) -> dict[str, list[str]]:
    fired: dict[str, list[str]] = {}
    for name, (burn, long_n, short_n) in WINDOWS.items():
        for i in range(long_n, len(rows) + 1):
            if ratio(rows[i - long_n:i]) > burn * BUDGET and ratio(rows[i - short_n:i]) > burn * BUDGET:
                fired.setdefault(name, []).append(f"{rows[i - 1]['minute'] // 60:02d}:{rows[i - 1]['minute'] % 60:02d}")
    return fired


def main(path: str) -> dict:
    rows = load(path)
    total = sum(r["requests"] for r in rows)
    errors = sum(r["errors_5xx"] for r in rows)
    sli = 1 - errors / total
    day_budget = BUDGET * total                    # errors allowed today at this traffic
    slow = sum(r["requests"] for r in rows if r["first_token_ms_p95"] > 1500) / total
    fired = alerts(rows)
    out = {"requests": total, "errors": errors, "availability_sli": round(sli, 5), "objective": OBJECTIVE,
           "budget_used_today": round(errors / day_budget, 2), "share_in_slow_windows": round(slow, 3),
           "page_alert_first_fired": fired.get("page", ["never"])[0], "ticket_alert_first_fired": fired.get("ticket", ["never"])[0]}
    for k, v in out.items():
        print(f"{k:<26} {v}")
    return out


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/requests-sample.csv")
