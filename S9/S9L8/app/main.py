"""Background work and streaming in FastAPI.

- BackgroundTasks: small follow-up work after the response is sent (a notification).
- A Redis job queue + separate worker process: long work (reports). The API answers 202 Accepted at once.
- Server-Sent Events: live job progress. StreamingResponse: a large CSV export without building it in memory.

    REDIS_URL=redis://127.0.0.1:6379/0 uvicorn app.main:app --port 8000      (and python worker.py)
"""
from __future__ import annotations

import asyncio
import csv
import io
from collections.abc import AsyncIterable, Iterator
from typing import Annotated

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Response
from fastapi.responses import StreamingResponse
from fastapi.sse import EventSourceResponse, ServerSentEvent
from pydantic import BaseModel, Field

from app import store

app = FastAPI(title="PaddyMaddy Ticket API (jobs and streaming)", version="3.2.0")
_r = None


def get_redis():
    global _r
    if _r is None:
        _r = store.connect()
    return _r


Redis = Annotated[object, Depends(get_redis)]


class TicketIn(BaseModel):
    title: str = Field(min_length=5, max_length=200)
    requester: str


class ReportRequest(BaseModel):
    status: str | None = Field(default=None, pattern="^(open|resolved)$")
    step_delay_s: float = Field(default=0.05, ge=0, le=1)
    fail: bool = False


def notify(r, ticket: dict) -> None:
    """Runs after the response has been sent: the caller never waits for it."""
    r.lpush("notifications", f"New ticket {ticket['id']} for {ticket['requester']}: {ticket['title']}")


@app.post("/v1/tickets", status_code=201)
def create_ticket(body: TicketIn, background: BackgroundTasks, r: Redis) -> dict:
    ticket = {"id": int(r.incr("ticket:seq")) + 1000, **body.model_dump()}
    background.add_task(notify, r, ticket)
    return ticket


@app.post("/v1/reports", status_code=202)
def request_report(body: ReportRequest, response: Response, r: Redis) -> dict:
    job_id = store.enqueue(r, "tickets_csv", body.model_dump())
    response.headers["Location"] = f"/v1/jobs/{job_id}"
    return {"job_id": job_id, "status": "queued"}


@app.get("/v1/jobs/{job_id}")
def job_status(job_id: str, r: Redis) -> dict:
    job = store.get_job(r, job_id)
    if job is None:
        raise HTTPException(404, "No such job")
    return {k: job[k] for k in ("id", "status", "progress", "attempts") if k in job} | ({"error": job["error"]} if "error" in job else {})


@app.get("/v1/jobs/{job_id}/events", response_class=EventSourceResponse)
async def job_events(job_id: str, r: Redis) -> AsyncIterable[ServerSentEvent]:
    """Pushes progress until the job is done or failed (a browser can follow it with EventSource)."""
    last = None
    for _ in range(600):                                        # at most ~2 minutes
        job = await asyncio.to_thread(store.get_job, r, job_id)
        if job is None:
            yield ServerSentEvent(data={"error": "no such job"}, event="error")
            return
        now = (job["status"], job["progress"])
        if now != last:
            yield ServerSentEvent(data={"status": job["status"], "progress": int(job["progress"])}, event="progress")
            last = now
        if job["status"] in ("done", "failed"):
            yield ServerSentEvent(data={"status": job["status"]}, event="end")
            return
        await asyncio.sleep(0.2)


@app.get("/v1/reports/{job_id}.csv")
def download(job_id: str, r: Redis) -> Response:
    text = r.get(f"report:{job_id}")
    if text is None:
        raise HTTPException(404, "Report not ready")
    return Response(text, media_type="text/csv", headers={"Content-Disposition": f'attachment; filename="tickets-{job_id}.csv"'})


@app.get("/v1/tickets/export.csv")
def export_all(rows: int = 100_000) -> StreamingResponse:
    """Streams rows as they are produced: memory stays flat whatever the size."""
    def generate() -> Iterator[str]:
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(["ticket_id", "priority"])
        for i in range(1, rows + 1):
            w.writerow([1000 + i, f"P{1 + i % 4}"])
            if i % 1000 == 0:
                yield buf.getvalue()
                buf.seek(0)
                buf.truncate()
        yield buf.getvalue()
    return StreamingResponse(generate(), media_type="text/csv")
