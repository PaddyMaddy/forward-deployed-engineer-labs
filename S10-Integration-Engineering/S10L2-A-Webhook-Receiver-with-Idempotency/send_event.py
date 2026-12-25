"""Send a signed test webhook to the receiver, the way ServiceNow (or any Standard Webhooks sender) would.

python send_event.py --number INC0010101                 one event
python send_event.py --number INC0010102 --times 3       the SAME webhook-id three times (a sender retrying)
python send_event.py --number INC0010103 --simulate flaky    fails twice, then succeeds
python send_event.py --number INC0010104 --simulate down     fails every time -> DLQ
"""
from __future__ import annotations

import argparse
import json
import os
import time
import uuid

import httpx

from app.signing import sign


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8000/webhooks/servicenow")
    ap.add_argument("--number", required=True)
    ap.add_argument("--simulate", choices=["flaky", "down"])
    ap.add_argument("--times", type=int, default=1)
    ap.add_argument("--id", default=None, help="webhook-id (default: a new msg_ id)")
    a = ap.parse_args()
    event = {"type": "incident.created", "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
             "data": {"number": a.number, "short_description": "VPN drops every 10 minutes (sample)", "priority": 2,
                      "caller": "paddy@paddymaddy.com", **({"simulate": a.simulate} if a.simulate else {})}}
    body = json.dumps(event).encode()
    msg_id = a.id or f"msg_{uuid.uuid4().hex[:24]}"
    for _ in range(a.times):
        ts = int(time.time())
        r = httpx.post(a.url, content=body, headers={
            "content-type": "application/json", "webhook-id": msg_id, "webhook-timestamp": str(ts),
            "webhook-signature": sign(os.environ["WEBHOOK_SECRET"], msg_id, ts, body)})
        print(r.status_code, r.text)


if __name__ == "__main__":
    main()
