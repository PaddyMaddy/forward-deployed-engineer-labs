"""Standard Webhooks signatures: HMAC-SHA256 over "<webhook-id>.<webhook-timestamp>.<raw body>".

Header format: webhook-signature: "v1,<base64 signature>" (several space-separated signatures are allowed,
which is how a sender rotates its secret without downtime). Secret format: "whsec_<base64 bytes>".
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import time

TOLERANCE_SECONDS = 300  # reject messages older or newer than 5 minutes (replay protection)


class SignatureError(ValueError):
    pass


def _key(secret: str) -> bytes:
    return base64.b64decode(secret.removeprefix("whsec_"))


def sign(secret: str, msg_id: str, timestamp: int, body: bytes) -> str:
    mac = hmac.new(_key(secret), f"{msg_id}.{timestamp}.".encode() + body, hashlib.sha256).digest()
    return "v1," + base64.b64encode(mac).decode()


def verify(secret: str, msg_id: str | None, timestamp: str | None, body: bytes, header: str | None,
           now: int | None = None) -> None:
    """Raise SignatureError unless the message is authentic and fresh. Always verify the RAW body bytes."""
    if not (msg_id and timestamp and header):
        raise SignatureError("missing webhook-id, webhook-timestamp or webhook-signature header")
    try:
        ts = int(timestamp)
    except ValueError:
        raise SignatureError("webhook-timestamp is not a number") from None
    now = int(time.time()) if now is None else now
    if abs(now - ts) > TOLERANCE_SECONDS:
        raise SignatureError("timestamp outside the 5 minute tolerance (possible replay)")
    expected = sign(secret, msg_id, ts, body).split(",", 1)[1]
    for candidate in header.split():
        version, _, sig = candidate.partition(",")
        if version == "v1" and hmac.compare_digest(sig, expected):   # constant-time comparison
            return
    raise SignatureError("no matching signature")
