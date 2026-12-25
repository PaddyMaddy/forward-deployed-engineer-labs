"""Optional transport: read events from an SQS queue into the same inbox. SQS standard queues deliver at least once,
so the same message can arrive twice; the inbox primary key absorbs it exactly like an HTTP retry."""
from __future__ import annotations

from .inbox import Inbox


def drain_sqs(sqs, url: str, inbox: Inbox) -> dict[str, int]:
    out = {"accepted": 0, "duplicate": 0}
    while True:
        msgs = sqs.receive_message(QueueUrl=url, MaxNumberOfMessages=10, WaitTimeSeconds=0, MessageAttributeNames=["webhook_id"]).get("Messages", [])
        if not msgs:
            return out
        for m in msgs:
            wid = m["MessageAttributes"]["webhook_id"]["StringValue"]
            out["accepted" if inbox.accept(wid, m["Body"].encode()) else "duplicate"] += 1
            sqs.delete_message(QueueUrl=url, ReceiptHandle=m["ReceiptHandle"])      # delete only after the inbox has it
