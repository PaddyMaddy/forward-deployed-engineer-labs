"""The AI service that runs on the EC2 instance: take a job from SQS, read the document from S3, summarize it,
write the summary back to S3, delete the job. Credentials come from the instance role (no keys on the server).

python worker.py --env dev --once        process what is waiting, then stop
"""
from __future__ import annotations

import argparse
import json
import re
import time

import boto3

import aws_env  # noqa: F401


def summarize(text: str, sentences: int = 2) -> str:
    """Stand-in for the LLM call: the first sentences of the longest paragraph. The real call uses the key from Secrets Manager."""
    para = max((p for p in text.split("\n\n") if p.strip()), key=len)
    return " ".join(re.split(r"(?<=[.!?])\s+", para.strip())[:sentences])


class Worker:
    def __init__(self, env: str):
        self.s3, self.sqs, self.sm = boto3.client("s3"), boto3.client("sqs"), boto3.client("secretsmanager")
        p = f"paddymaddy-{env}"
        self.bucket = f"{p}-summaries"
        self.queue = self.sqs.get_queue_url(QueueName=f"{p}-summary-jobs")["QueueUrl"]
        self.api_key = json.loads(self.sm.get_secret_value(SecretId=f"{p}/llm-api-key")["SecretString"])["api_key"]   # read once at start

    def process_once(self, wait: int = 0) -> list[str]:
        done = []
        for m in self.sqs.receive_message(QueueUrl=self.queue, MaxNumberOfMessages=10, WaitTimeSeconds=wait).get("Messages", []):
            job = json.loads(m["Body"])
            text = self.s3.get_object(Bucket=self.bucket, Key=job["doc_key"])["Body"].read().decode()
            out_key = job["doc_key"].replace("docs/", "summaries/", 1).rsplit(".", 1)[0] + ".json"
            self.s3.put_object(Bucket=self.bucket, Key=out_key, ContentType="application/json",
                               Body=json.dumps({"doc": job["doc_key"], "summary": summarize(text), "requested_by": job.get("requested_by")}).encode())
            self.sqs.delete_message(QueueUrl=self.queue, ReceiptHandle=m["ReceiptHandle"])   # only after the summary is safely stored
            done.append(out_key)
        return done


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", default="dev")
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--loop", action="store_true")
    a = ap.parse_args()
    w = Worker(a.env)
    while True:
        for key in w.process_once(wait=0 if a.once else 20):
            print("summary written:", key, flush=True)
        if a.once:
            return
        time.sleep(1)


if __name__ == "__main__":
    main()
