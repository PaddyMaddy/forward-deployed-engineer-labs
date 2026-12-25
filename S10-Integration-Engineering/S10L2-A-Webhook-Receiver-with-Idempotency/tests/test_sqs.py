"""SQS variant tested against moto, a local AWS emulator (no AWS account needed)."""
import os

import boto3
import pytest
from moto import mock_aws

from app.sqs_backend import create_queues, process_batch, send


@pytest.fixture
def sqs():
    os.environ.update(AWS_DEFAULT_REGION="us-east-1", AWS_ACCESS_KEY_ID="testing", AWS_SECRET_ACCESS_KEY="testing")
    with mock_aws():
        yield boto3.client("sqs")


def count(sqs, url):
    return int(sqs.get_queue_attributes(QueueUrl=url, AttributeNames=["ApproximateNumberOfMessages"])["Attributes"]["ApproximateNumberOfMessages"])


def test_success_deletes_the_message(sqs):
    url, dlq = create_queues(sqs)
    send(sqs, url, "msg_1", {"type": "incident.created", "data": {"number": "INC0010101"}})
    assert process_batch(sqs, url, lambda body: None) == {"ok": 1, "failed": 0}
    assert count(sqs, url) == 0 and count(sqs, dlq) == 0


def test_poison_message_is_redriven_to_the_dlq_after_three_receives(sqs):
    url, dlq = create_queues(sqs, max_receives=3)
    send(sqs, url, "msg_2", {"type": "incident.created", "data": {"number": "INC0010104"}})

    def boom(body):
        raise RuntimeError("downstream down")

    results = [process_batch(sqs, url, boom, backoff=lambda n: 0) for _ in range(4)]
    assert results[:3] == [{"ok": 0, "failed": 1}] * 3 and results[3] == {"ok": 0, "failed": 0}
    assert count(sqs, dlq) == 1
