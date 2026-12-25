"""Post-deploy checks (the security checklist in DESIGN.md, as code). Exit code 1 on any failure.

python check.py --env prod
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import boto3

import aws_env  # noqa: F401
from verify import problems as network_problems


def check(env: str) -> list[tuple[str, bool]]:
    st = json.loads((Path("outputs") / f"{env}.json").read_text())
    rds, s3, ec2, asg, cw = (boto3.client(x) for x in ("rds", "s3", "ec2", "autoscaling", "cloudwatch"))
    db = rds.describe_db_instances(DBInstanceIdentifier=st["db"])["DBInstances"][0]
    bpa = s3.get_public_access_block(Bucket=st["bucket"])["PublicAccessBlockConfiguration"]
    lt = ec2.describe_launch_template_versions(LaunchTemplateName=st["launch_template"], Versions=["$Latest"])["LaunchTemplateVersions"][0]["LaunchTemplateData"]
    group = asg.describe_auto_scaling_groups(AutoScalingGroupNames=[st["asg"]])["AutoScalingGroups"][0]
    alarms = cw.describe_alarms(AlarmNames=st["alarms"])["MetricAlarms"]
    prod = env == "prod"
    return [
        ("network: only the ALB is open to the internet", network_problems(st["network"]["vpc"]) == []),
        ("rds: private and encrypted", not db["PubliclyAccessible"] and db["StorageEncrypted"]),
        ("rds: Multi-AZ and deletion protection (prod)", (db["MultiAZ"] and db["DeletionProtection"]) or not prod),
        ("s3: Block Public Access fully on", all(bpa.values())),
        ("launch template: IMDSv2 required, encrypted volume", lt["MetadataOptions"]["HttpTokens"] == "required" and lt["BlockDeviceMappings"][0]["Ebs"]["Encrypted"]),
        ("autoscaling: 2 AZs, min 2 (prod)", len(group["AvailabilityZones"]) == 2 and (group["MinSize"] >= 2 or not prod)),
        ("alarms: notify on-call", len(alarms) == 3 and all(a["AlarmActions"] for a in alarms)),
    ]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", default="dev")
    results = check(ap.parse_args().env)
    for name, ok in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
    sys.exit(0 if all(ok for _, ok in results) else 1)
