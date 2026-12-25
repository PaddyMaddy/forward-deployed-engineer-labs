"""Practice helper: load sample Cost Explorer results into moto and start tagged instances, so cost_report.py and
office_hours.py have something to show. Real AWS needs none of this.

python seed_sample_costs.py
"""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

import boto3
import requests

import aws_env  # noqa: F401
import os

DAILY = json.loads((Path(__file__).parent / "data" / "aws-daily-costs.json").read_text())


def ce_results(start: date, days: int) -> list[dict]:
    out = []
    for i in range(days):
        d = start + timedelta(days=i)
        week = 1 if i >= 7 else 0
        groups = [{"Keys": [f"Environment${env}", svc], "Metrics": {"UnblendedCost": {"Amount": f"{cost[week]:.4f}", "Unit": "USD"}}}
                  for env, services in DAILY.items() for svc, cost in services.items()]
        out.append({"TimePeriod": {"Start": d.isoformat(), "End": (d + timedelta(days=1)).isoformat()}, "Total": {}, "Groups": groups, "Estimated": False})
    return out


def seed(endpoint: str | None = None) -> None:
    base = endpoint or os.getenv("AWS_ENDPOINT_URL") or "http://motoapi.amazonaws.com"
    body = {"results": [{"ResultsByTime": ce_results(date(2026, 11, 16), 14)}]}
    requests.post(f"{base}/moto-api/static/ce/cost-and-usage-results", json=body, timeout=10).raise_for_status()
    ec2 = boto3.client("ec2")
    ami = boto3.client("ssm").get_parameter(Name="/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-arm64")["Parameter"]["Value"]
    for env, sched in (("dev", "office-hours"), ("test", "office-hours"), ("prod", "always-on")):
        ec2.run_instances(ImageId=ami, InstanceType="t4g.small", MinCount=1, MaxCount=1, TagSpecifications=[{"ResourceType": "instance", "Tags": [
            {"Key": "Environment", "Value": env}, {"Key": "Schedule", "Value": sched}, {"Key": "Name", "Value": f"paddymaddy-{env}-api"}]}])


if __name__ == "__main__":
    seed()
    print("sample costs and three tagged instances loaded into moto")
