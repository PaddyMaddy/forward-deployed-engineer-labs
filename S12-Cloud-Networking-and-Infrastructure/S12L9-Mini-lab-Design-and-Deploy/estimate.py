"""Rough monthly cost estimate per environment from list prices (data/prices.json, us-east-1, checked 2026-12-01). Use it to compare options, then
confirm with the AWS Pricing Calculator.

python estimate.py --env prod
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from deploy import SIZES

PRICES = json.loads((Path(__file__).parent / "data" / "prices.json").read_text())
HOURS = 730
USAGE = {"dev": dict(lcu=1, nat_gb=20, s3_gb=10, sqs_m=1, db_gb=20, avg_instances=1),
         "test": dict(lcu=1, nat_gb=40, s3_gb=20, sqs_m=2, db_gb=20, avg_instances=1),
         "prod": dict(lcu=4, nat_gb=300, s3_gb=200, sqs_m=30, db_gb=50, avg_instances=3)}


def estimate(env: str) -> dict[str, float]:
    s, u, p = SIZES[env], USAGE[env], PRICES
    nat_count = 2 if env == "prod" else 1
    lines = {
        f"EC2 {u['avg_instances']} x {s['itype']}": u["avg_instances"] * p["ec2_hour"][s["itype"]] * HOURS,
        f"RDS {s['db']}{' Multi-AZ' if s['multi_az'] else ''}": (p["rds_multi_az_hour"] if s["multi_az"] else p["rds_hour"])[s["db"]] * HOURS + u["db_gb"] * (p["rds_gp3_multi_az_gb_month"] if s["multi_az"] else p["rds_gp3_gb_month"]),
        "Application Load Balancer": (p["alb_hour"] + u["lcu"] * p["alb_lcu_hour"]) * HOURS,
        f"NAT gateway x {nat_count}": nat_count * p["nat_hour"] * HOURS + u["nat_gb"] * p["nat_gb"],
        "S3, SQS, Secrets Manager": u["s3_gb"] * p["s3_gb_month"] + u["sqs_m"] * p["sqs_million_requests"] + 2 * p["secret_month"],
    }
    lines["TOTAL (USD/month, excl. LLM usage, data transfer out, tax)"] = sum(lines.values())
    return {k: round(v, 2) for k, v in lines.items()}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", default="prod")
    for k, v in estimate(ap.parse_args().env).items():
        print(f"{k:<62}{v:>10.2f}")
