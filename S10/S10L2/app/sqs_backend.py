"""The same pattern on Amazon SQS: the queue does the retry bookkeeping, a redrive policy moves poison messages to a DLQ.

- Standard queue + redrive policy (maxReceiveCount=3) -> after 3 failed receives the message lands in the DLQ.
- Backoff: on failure we extend the message's visibility timeout (2, 4, 8 ... seconds) instead of deleting it.
- A FIFO queue can drop duplicates by MessageDeduplicationId, but only inside a 5 minute window: the consumer
  must still be idempotent.
"""
from __future__ import annotations

import json


def create_queues(sqs, name: str = "paddymaddy-webhooks", max_receives: int = 3) -> tuple[str, str]:
    dlq_url = sqs.create_queue(QueueName=f"{name}-dlq", Attributes={"MessageRetentionPeriod": "1209600"})["QueueUrl"]
    dlq_arn = sqs.get_queue_attributes(QueueUrl=dlq_url, AttributeNames=["QueueArn"])["Attributes"]["QueueArn"]
    url = sqs.create_queue(QueueName=name, Attributes={
        "VisibilityTimeout": "30",
        "RedrivePolicy": json.dumps({"deadLetterTargetArn": dlq_arn, "maxReceiveCount": str(max_receives)}),
    })["QueueUrl"]
    return url, dlq_url


def send(sqs, url: str, webhook_id: str, event: dict) -> str:
    return sqs.send_message(QueueUrl=url, MessageBody=json.dumps({"id": webhook_id, "event": event}),
                            MessageAttributes={"webhook_id": {"DataType": "String", "StringValue": webhook_id}})["MessageId"]


def visibility_for(receive_count: int) -> int:
    return min(900, 2 ** receive_count)                       # 2, 4, 8 ... seconds, at most 15 minutes


def process_batch(sqs, url: str, handler, backoff=visibility_for, wait_seconds: int = 0) -> dict[str, int]:
    """Receive up to 10 messages; delete on success, back off on failure. Use wait_seconds=20 in production (long polling)."""
    out = {"ok": 0, "failed": 0}
    msgs = sqs.receive_message(QueueUrl=url, MaxNumberOfMessages=10, WaitTimeSeconds=wait_seconds,
                               MessageSystemAttributeNames=["ApproximateReceiveCount"]).get("Messages", [])
    for m in msgs:
        count = int(m["Attributes"]["ApproximateReceiveCount"])
        try:
            handler(json.loads(m["Body"]))
        except Exception:
            sqs.change_message_visibility(QueueUrl=url, ReceiptHandle=m["ReceiptHandle"], VisibilityTimeout=backoff(count))
            out["failed"] += 1
        else:
            sqs.delete_message(QueueUrl=url, ReceiptHandle=m["ReceiptHandle"])
            out["ok"] += 1
    return out
