"""Fail when an IAM policy is broader than it needs to be. python policy_lint.py <role-name>"""
from __future__ import annotations

import json
import sys

import boto3

import aws_env  # noqa: F401

DANGEROUS = {"iam:PassRole", "iam:*", "sts:AssumeRole", "s3:DeleteBucket", "kms:Decrypt"}


def lint(policy: dict) -> list[str]:
    issues = []
    for st in policy["Statement"]:
        actions = st["Action"] if isinstance(st["Action"], list) else [st["Action"]]
        resources = st["Resource"] if isinstance(st["Resource"], list) else [st["Resource"]]
        sid = st.get("Sid", "?")
        if any(a == "*" or a.endswith(":*") for a in actions):
            issues.append(f"{sid}: wildcard action {actions}")
        if any(r == "*" for r in resources):
            issues.append(f"{sid}: applies to every resource")
        if DANGEROUS & set(actions):
            issues.append(f"{sid}: sensitive action {sorted(DANGEROUS & set(actions))}")
    return issues


if __name__ == "__main__":
    iam = boto3.client("iam")
    role = sys.argv[1]
    found = []
    for name in iam.list_role_policies(RoleName=role)["PolicyNames"]:
        doc = iam.get_role_policy(RoleName=role, PolicyName=name)["PolicyDocument"]
        doc = json.loads(doc) if isinstance(doc, str) else doc
        found += [f"{name}: {i}" for i in lint(doc)]
    print("\n".join(found) if found else f"OK: {role} has no wildcard or sensitive permissions")
    sys.exit(1 if found else 0)
