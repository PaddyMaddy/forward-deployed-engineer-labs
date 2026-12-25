import json
import time
import uuid
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import httpx

from app.signing import sign
from conftest import SECRET


def deliver(api, msg_id, body):
    ts = int(time.time())
    return httpx.post(api + "/webhooks/servicenow", content=body,
                      headers={"webhook-id": msg_id, "webhook-timestamp": str(ts), "webhook-signature": sign(SECRET, msg_id, ts, body)})


def test_fifty_parallel_copies_store_exactly_one_event(servers):
    msg_id = f"msg_{uuid.uuid4().hex[:12]}"
    body = json.dumps({"type": "incident.created", "data": {"number": "INC0010002"}}).encode()
    with ThreadPoolExecutor(max_workers=25) as pool:
        codes = Counter(r.status_code for r in pool.map(lambda _: deliver(servers["api"], msg_id, body), range(50)))
    assert codes == {202: 1, 200: 49}
    ev = [e for e in httpx.get(servers["api"] + "/admin/events").json() if e["webhook_id"] == msg_id]
    assert len(ev) == 1 and ev[0]["deliveries"] == 50


def test_same_id_with_a_different_body_is_409(servers):
    msg_id = f"msg_{uuid.uuid4().hex[:12]}"
    assert deliver(servers["api"], msg_id, b'{"type":"incident.created","data":{"number":"INC0010001"}}').status_code == 202
    assert deliver(servers["api"], msg_id, b'{"type":"incident.created","data":{"number":"INC0010004"}}').status_code == 409


def test_unsigned_request_is_401(servers):
    assert httpx.post(servers["api"] + "/webhooks/servicenow", content=b"{}").status_code == 401
