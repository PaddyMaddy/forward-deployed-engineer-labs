"""Idempotency-Key for POST (IETF draft "The Idempotency-Key HTTP Header Field").

First request: reserve the key (SET NX), run the handler, store status + body for 24 h.
Retry with the same key and body: return the stored response (header Idempotent-Replayed: true), nothing runs twice.
Same key, different body: 422. Same key while the first request is still running: 409.
"""
from __future__ import annotations

import hashlib
import json
from collections.abc import Awaitable, Callable

from fastapi import HTTPException
from fastapi.responses import JSONResponse

TTL = 24 * 3600


async def run_once(r, scope: str, key: str, body: dict, handler: Callable[[], Awaitable[tuple[int, dict]]]) -> JSONResponse:
    if not 8 <= len(key) <= 128:
        raise HTTPException(400, "Idempotency-Key must be 8-128 characters")
    rkey = f"idem:{scope}:{key}"
    fingerprint = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    if await r.set(rkey, json.dumps({"state": "running", "fp": fingerprint}), nx=True, ex=60):
        try:
            status, payload = await handler()
        except Exception:
            await r.delete(rkey)                                # let the client retry after a failure
            raise
        await r.set(rkey, json.dumps({"state": "done", "fp": fingerprint, "status": status, "body": payload}), ex=TTL)
        return JSONResponse(payload, status_code=status)
    saved = json.loads(await r.get(rkey))
    if saved["fp"] != fingerprint:
        raise HTTPException(422, "Idempotency-Key was already used with a different request body")
    if saved["state"] == "running":
        raise HTTPException(409, "A request with this Idempotency-Key is still being processed")
    return JSONResponse(saved["body"], status_code=saved["status"], headers={"Idempotent-Replayed": "true"})
