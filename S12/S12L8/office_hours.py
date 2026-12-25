"""Stop dev and test instances outside office hours (tag Schedule=office-hours). Run every hour from EventBridge Scheduler,
cron, or a CI job. Prod is never touched.

python office_hours.py --now 2026-11-30T21:00:00-05:00
"""
from __future__ import annotations

import argparse
from datetime import datetime

import boto3

import aws_env  # noqa: F401

OPEN, CLOSE = 8, 20          # 08:00 to 20:00 local time, Monday to Friday


def should_run(now: datetime) -> bool:
    return now.weekday() < 5 and OPEN <= now.hour < CLOSE


def apply(now: datetime) -> dict[str, list[str]]:
    ec2 = boto3.client("ec2")
    res = ec2.describe_instances(Filters=[{"Name": "tag:Schedule", "Values": ["office-hours"]},
                                          {"Name": "tag:Environment", "Values": ["dev", "test"]},
                                          {"Name": "instance-state-name", "Values": ["running", "stopped"]}])
    inst = [i for r in res["Reservations"] for i in r["Instances"]]
    if should_run(now):
        ids = [i["InstanceId"] for i in inst if i["State"]["Name"] == "stopped"]
        if ids:
            ec2.start_instances(InstanceIds=ids)
        return {"started": ids, "stopped": []}
    ids = [i["InstanceId"] for i in inst if i["State"]["Name"] == "running"]
    if ids:
        ec2.stop_instances(InstanceIds=ids)
    return {"started": [], "stopped": ids}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--now", type=datetime.fromisoformat, default=datetime.now().astimezone())
    a = ap.parse_args()
    print(apply(a.now))
