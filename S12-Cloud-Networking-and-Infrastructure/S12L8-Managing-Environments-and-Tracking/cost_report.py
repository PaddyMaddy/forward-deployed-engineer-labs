"""Weekly cost report by environment and service, from AWS Cost Explorer and an Azure Cost Management export.

python cost_report.py --aws --azure data/azure-cost-export.csv --start 2026-11-16 --end 2026-11-30
Cost Explorer API calls cost $0.01 each: this script makes one call per run.
"""
from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

import boto3

import aws_env  # noqa: F401

Rows = list[tuple[str, str, str, str, float]]        # (cloud, week_start, environment, service, cost)


def aws_costs(start: str, end: str) -> Rows:
    ce = boto3.client("ce", region_name="us-east-1")     # Cost Explorer is a global service served from us-east-1
    rows: Rows = []
    token = None
    while True:
        kw = {"NextPageToken": token} if token else {}
        r = ce.get_cost_and_usage(TimePeriod={"Start": start, "End": end}, Granularity="DAILY", Metrics=["UnblendedCost"],
                                  GroupBy=[{"Type": "TAG", "Key": "Environment"}, {"Type": "DIMENSION", "Key": "SERVICE"}], **kw)
        for day in r["ResultsByTime"]:
            week = week_start(day["TimePeriod"]["Start"])
            for g in day["Groups"]:
                env = g["Keys"][0].split("$", 1)[1] or "untagged"     # tag keys come back as "Environment$dev"
                rows.append(("aws", week, env, g["Keys"][1], float(g["Metrics"]["UnblendedCost"]["Amount"])))
        token = r.get("NextPageToken")
        if not token:
            return rows


def azure_costs(path: Path) -> Rows:
    """Azure Cost Management export (actual cost, daily). Tags arrive as a JSON-like string."""
    rows: Rows = []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            env = next((part.split(":")[1].strip().strip('"') for part in r["Tags"].strip("{}").split(",") if '"Environment"' in part), "untagged")
            rows.append(("azure", week_start(r["Date"]), env, r["MeterCategory"], float(r["CostInBillingCurrency"])))
    return rows


def week_start(day: str) -> str:
    d = date.fromisoformat(day[:10])
    return (d - timedelta(days=d.weekday())).isoformat()


def report(rows: Rows, budgets: dict[str, float]) -> str:
    weeks = sorted({r[1] for r in rows})
    by_env: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    by_service: dict[str, float] = defaultdict(float)
    for cloud, week, env, service, cost in rows:
        by_env[env][week] += cost
        if week == weeks[-1]:
            by_service[f"{cloud}:{service}"] += cost
    lines = [f"Cost report, weeks {weeks[0]} to {weeks[-1]} (USD)", "", f"{'environment':<12}{'last week':>12}{'this week':>12}{'change':>9}  flags"]
    for env in sorted(by_env):
        prev, cur = by_env[env].get(weeks[-2], 0.0) if len(weeks) > 1 else 0.0, by_env[env][weeks[-1]]
        change = (cur - prev) / prev * 100 if prev else 0.0
        flags = []
        if change > 30:
            flags.append("SPIKE (>30%)")
        if env == "untagged" and cur > 0:
            flags.append("UNTAGGED SPEND")
        if env in budgets and cur * 30 / 7 > budgets[env]:
            flags.append(f"ON TRACK TO EXCEED ${budgets[env]:.0f}/month")
        shown = f"{change:>8.0f}%" if prev else f"{'new':>9}"
        lines.append(f"{env:<12}{prev:>12.2f}{cur:>12.2f}{shown}  {', '.join(flags)}".rstrip())
    lines += ["", "Top services this week:"]
    lines += [f"  {svc:<44}{cost:>10.2f}" for svc, cost in sorted(by_service.items(), key=lambda kv: -kv[1])[:5]]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--aws", action="store_true")
    ap.add_argument("--azure", type=Path)
    ap.add_argument("--start", default="2026-11-16")
    ap.add_argument("--end", default="2026-11-30")
    a = ap.parse_args()
    rows = (aws_costs(a.start, a.end) if a.aws else []) + (azure_costs(a.azure) if a.azure else [])
    print(report(rows, budgets={"dev": 50, "test": 150, "prod": 1200}))


if __name__ == "__main__":
    main()
