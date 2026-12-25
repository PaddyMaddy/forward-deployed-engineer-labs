"""Webhook receiver: verify, deduplicate, enqueue, answer fast. The work happens in the worker, not in the request."""
from __future__ import annotations

import asyncio
import json
import os
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse

from .queue import JobQueue
from .signing import SignatureError, verify
from .store import make_redis
from .worker import run_once


def get_queue() -> JobQueue:
    return JobQueue(make_redis())


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = None
    if os.getenv("INLINE_WORKER") == "1":         # practice mode: worker inside the API process
        async def loop():
            q = get_queue()
            while True:
                if not await asyncio.to_thread(run_once, q, lambda m: print(m, flush=True)):
                    await asyncio.sleep(0.2)
        task = asyncio.create_task(loop())
    yield
    if task:
        task.cancel()


app = FastAPI(title="PaddyMaddy webhook receiver", version="1.0.0", lifespan=lifespan)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/webhooks/servicenow", status_code=202)
async def receive(request: Request,
                  webhook_id: str | None = Header(default=None),
                  webhook_timestamp: str | None = Header(default=None),
                  webhook_signature: str | None = Header(default=None),
                  q: JobQueue = Depends(get_queue)):
    body = await request.body()                              # raw bytes: what was signed
    try:
        verify(os.environ["WEBHOOK_SECRET"], webhook_id, webhook_timestamp, body, webhook_signature)
    except SignatureError as e:
        raise HTTPException(status_code=401, detail=str(e)) from None
    if not q.mark_seen(webhook_id):
        return JSONResponse({"status": "duplicate", "id": webhook_id}, status_code=200)
    try:
        q.enqueue({"id": webhook_id, "event": json.loads(body), "attempts": 0})
    except Exception:
        q.forget(webhook_id)                                   # let the sender's retry try again
        raise
    return {"status": "queued", "id": webhook_id}


@app.get("/admin/stats")
def stats(q: JobQueue = Depends(get_queue)) -> dict:
    return q.stats()


@app.get("/admin/dlq")
def dlq(q: JobQueue = Depends(get_queue)) -> list[dict]:
    return q.dlq()


@app.post("/admin/dlq/{webhook_id}/replay")
def replay(webhook_id: str, q: JobQueue = Depends(get_queue)) -> dict:
    if not q.replay(webhook_id):
        raise HTTPException(status_code=404, detail="not in the DLQ")
    return {"status": "replayed", "id": webhook_id}
