"""Chaos sender: deliver the SAME signed event many times at once (what a retrying sender plus a flaky network does).

python fire_duplicates.py --number INC0010002 --copies 20
"""
from __future__ import annotations

import argparse
import json
import os
import time
import uuid
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import httpx

from app.signing import sign


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8000/webhooks/servicenow")
    ap.add_argument("--number", default="INC0010002")
    ap.add_argument("--copies", type=int, default=20)
    ap.add_argument("--id", default=None)
    a = ap.parse_args()
    msg_id = a.id or f"msg_{uuid.uuid4().hex[:24]}"
    body = json.dumps({"type": "incident.created", "data": {"number": a.number, "caller": "paddy@paddymaddy.com"}}).encode()

    def deliver(_):
        ts = int(time.time())
        return httpx.post(a.url, content=body, headers={"webhook-id": msg_id, "webhook-timestamp": str(ts),
                          "webhook-signature": sign(os.environ["WEBHOOK_SECRET"], msg_id, ts, body)}).json()["status"]

    with ThreadPoolExecutor(max_workers=a.copies) as pool:
        print(f"{msg_id}: {dict(Counter(pool.map(deliver, range(a.copies))))}")


if __name__ == "__main__":
    main()
