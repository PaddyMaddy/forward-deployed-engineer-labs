"""Watch an SQS redrive policy move a poison message to the DLQ.

python sqs_demo.py            runs against moto, a local AWS emulator (no account, no cost)
python sqs_demo.py --aws      runs against your real AWS account (uses your AWS CLI profile; creates two queues)
"""
from __future__ import annotations

import argparse
import contextlib
import os

import boto3

from app.sqs_backend import create_queues, process_batch, send


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--aws", action="store_true")
    a = ap.parse_args()
    ctx = contextlib.nullcontext()
    if not a.aws:
        from moto import mock_aws
        os.environ.setdefault("AWS_DEFAULT_REGION", "us-east-1")
        os.environ.update(AWS_ACCESS_KEY_ID="testing", AWS_SECRET_ACCESS_KEY="testing")
        ctx = mock_aws()
    with ctx:
        sqs = boto3.client("sqs")
        url, dlq = create_queues(sqs, max_receives=3)
        print("queue:", url.rsplit("/", 1)[-1], "| dlq:", dlq.rsplit("/", 1)[-1], "| maxReceiveCount=3")
        send(sqs, url, "msg_ok", {"type": "incident.created", "data": {"number": "INC0010101"}})
        print("good message ->", process_batch(sqs, url, lambda body: None))
        send(sqs, url, "msg_poison", {"type": "incident.created", "data": {"number": "INC0010104"}})

        def downstream_down(body):
            raise RuntimeError("downstream ticketing API timed out")

        for n in range(1, 5):
            print(f"receive {n}: poison message ->", process_batch(sqs, url, downstream_down, backoff=lambda c: 0))
        got = sqs.receive_message(QueueUrl=dlq, MessageAttributeNames=["All"]).get("Messages", [])
        print("in DLQ:", [m["MessageAttributes"]["webhook_id"]["StringValue"] for m in got])


if __name__ == "__main__":
    main()
