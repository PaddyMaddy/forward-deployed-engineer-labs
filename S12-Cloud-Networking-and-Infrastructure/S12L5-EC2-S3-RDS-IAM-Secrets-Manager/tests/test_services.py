import json
from pathlib import Path

import boto3

from network import build_network
from policy_lint import lint
from services import create_services, least_privilege_policy
from submit import submit
from worker import Worker, summarize

DOC = Path(__file__).parent.parent / "data" / "vpn-incident-review.md"


def test_services_are_private_encrypted_and_least_privilege():
    out = create_services("dev", build_network("dev"))
    assert out["db"] == {**out["db"], "engine": "postgres 18.4", "public": False, "encrypted": True, "multi_az": False}
    assert out["db"]["master_secret"].startswith("rds!db-") and out["instance"]["imdsv2"] == "required"
    s3 = boto3.client("s3")
    rule = s3.get_bucket_encryption(Bucket=out["bucket"])["ServerSideEncryptionConfiguration"]["Rules"][0]
    assert rule["ApplyServerSideEncryptionByDefault"]["SSEAlgorithm"] == "aws:kms"
    doc = boto3.client("iam").get_role_policy(RoleName=out["role"], PolicyName="summary-worker-least-privilege")["PolicyDocument"]
    assert lint(doc if isinstance(doc, dict) else json.loads(doc)) == []


def test_lint_catches_a_lazy_policy():
    lazy = {"Statement": [{"Sid": "Everything", "Effect": "Allow", "Action": ["s3:*"], "Resource": "*"}]}
    assert lint(lazy) == ["Everything: wildcard action ['s3:*']", "Everything: applies to every resource"]
    assert lint(least_privilege_policy("b", "arn:aws:sqs:us-east-1:123456789012:q", ["arn:s"])) == []


def test_end_to_end_job_from_queue_to_summary():
    create_services("dev", build_network("dev"))
    key = submit("dev", DOC)
    done = Worker("dev").process_once()
    assert key == "docs/vpn-incident-review.md" and done == ["summaries/vpn-incident-review.json"]
    body = json.loads(boto3.client("s3").get_object(Bucket="paddymaddy-dev-summaries", Key=done[0])["Body"].read())
    assert body["summary"].startswith("Between Monday and Wednesday, 37 users reported") and body["requested_by"] == "paddy@paddymaddy.com"
    assert Worker("dev").process_once() == []                      # the job was deleted after success


def test_summarize_takes_the_longest_paragraph():
    assert summarize("Short.\n\nThis one is longer. It has two sentences. And a third.") == "This one is longer. It has two sentences."
