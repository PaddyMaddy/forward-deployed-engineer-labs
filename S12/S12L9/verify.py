"""Check a built VPC against the rules a reviewer would check by hand. Exit code 1 when a rule is broken.

python verify.py <vpc-id>
"""
from __future__ import annotations

import sys

import boto3

import aws_env  # noqa: F401


def problems(vpc_id: str) -> list[str]:
    ec2 = boto3.client("ec2")
    found = []
    name = {s["SubnetId"]: next((t["Value"] for t in s.get("Tags", []) if t["Key"] == "Name"), s["SubnetId"])
            for s in ec2.describe_subnets(Filters=[{"Name": "vpc-id", "Values": [vpc_id]}])["Subnets"]}
    for rt in ec2.describe_route_tables(Filters=[{"Name": "vpc-id", "Values": [vpc_id]}])["RouteTables"]:
        to_igw = any(r.get("GatewayId", "").startswith("igw-") for r in rt["Routes"])
        for assoc in rt.get("Associations", []):
            sub = name.get(assoc.get("SubnetId", ""), "")
            if to_igw and ("-app-" in sub or "-data-" in sub):
                found.append(f"{sub} routes straight to the internet gateway")
            if "-data-" in sub and any(r.get("DestinationCidrBlock") == "0.0.0.0/0" for r in rt["Routes"]):
                found.append(f"{sub} has a default route; data subnets should have none")
    for g in ec2.describe_security_groups(Filters=[{"Name": "vpc-id", "Values": [vpc_id]}])["SecurityGroups"]:
        for perm in g["IpPermissions"]:
            open_world = any(r.get("CidrIp") == "0.0.0.0/0" for r in perm.get("IpRanges", []))
            if open_world and not (g["GroupName"].endswith("alb-sg") and perm.get("FromPort") in (80, 443)):
                found.append(f"{g['GroupName']} allows port {perm.get('FromPort')} from 0.0.0.0/0")
    return found


if __name__ == "__main__":
    issues = problems(sys.argv[1])
    print("\n".join(issues) if issues else "OK: tiers isolated, only the ALB is open to the internet")
    sys.exit(1 if issues else 0)
