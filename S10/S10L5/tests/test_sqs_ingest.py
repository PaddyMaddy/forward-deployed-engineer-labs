import os

import boto3
from moto import mock_aws

from app.sqs_ingest import drain_sqs


def test_sqs_duplicates_are_absorbed_by_the_inbox(inbox):
    os.environ.update(AWS_DEFAULT_REGION="us-east-1", AWS_ACCESS_KEY_ID="testing", AWS_SECRET_ACCESS_KEY="testing")
    with mock_aws():
        sqs = boto3.client("sqs")
        url = sqs.create_queue(QueueName="paddymaddy-incident-events")["QueueUrl"]
        for wid in ["msg_1", "msg_1", "msg_2"]:              # at-least-once: msg_1 delivered twice
            sqs.send_message(QueueUrl=url, MessageBody='{"type":"incident.created","data":{"number":"INC0010001"}}',
                             MessageAttributes={"webhook_id": {"DataType": "String", "StringValue": wid}})
        assert drain_sqs(sqs, url, inbox) == {"accepted": 2, "duplicate": 1}
    assert inbox.stats()["pending"] == 2
