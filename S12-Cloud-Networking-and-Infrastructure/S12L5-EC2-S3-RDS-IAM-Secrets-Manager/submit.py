"""Upload a document and queue a summary job (what the web API does when a user clicks Summarize).

python submit.py --env dev data/vpn-incident-review.md
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import boto3

import aws_env  # noqa: F401


def submit(env: str, path: Path, user: str = "paddy@paddymaddy.com") -> str:
    p = f"paddymaddy-{env}"
    key = f"docs/{path.name}"
    boto3.client("s3").put_object(Bucket=f"{p}-summaries", Key=key, Body=path.read_bytes())
    sqs = boto3.client("sqs")
    sqs.send_message(QueueUrl=sqs.get_queue_url(QueueName=f"{p}-summary-jobs")["QueueUrl"], MessageBody=json.dumps({"doc_key": key, "requested_by": user}))
    return key


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", default="dev")
    ap.add_argument("files", nargs="+", type=Path)
    a = ap.parse_args()
    for f in a.files:
        print("queued:", submit(a.env, f))
