"""Tell other systems which accounts changed: one Kafka message per account, keyed by account_id.
Sends only when KAFKA_BOOTSTRAP is set (a broker, such as the one in the Kafka demo's docker-compose.yml); otherwise returns the messages."""
from __future__ import annotations

import json
import os

import polars as pl

TOPIC = "crm-account-changes"


def messages(df: pl.DataFrame, run_id: str) -> list[tuple[str, str]]:
    return [(r["account_id"], json.dumps({"run_id": run_id, "account_id": r["account_id"], "status": r["status"],
                                          "state": r["state"]}, sort_keys=True))
            for r in df.select("account_id", "status", "state").to_dicts()]


def send(msgs: list[tuple[str, str]]) -> int:
    if not os.getenv("KAFKA_BOOTSTRAP"):
        return 0
    from confluent_kafka import Producer
    p = Producer({"bootstrap.servers": os.environ["KAFKA_BOOTSTRAP"], "acks": "all", "enable.idempotence": True,
                  "partitioner": "murmur2_random"})
    for key, value in msgs:
        p.produce(TOPIC, key=key.encode(), value=value.encode())
    return len(msgs) - p.flush(10)
