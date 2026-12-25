"""API service: accepts summary jobs, puts them on Redis, reads results from PostgreSQL."""
from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Annotated

import redis
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text

from . import db, queue


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="PaddyMaddy summary jobs", version="1.0.0", lifespan=lifespan)


def redis_client() -> redis.Redis:
    return queue.client()


RedisDep = Annotated[redis.Redis, Depends(redis_client)]       # FastAPI's recommended Annotated style


class NewJob(BaseModel):
    text: str = Field(min_length=20, max_length=50_000)


@app.get("/health")
def health(r: RedisDep) -> dict:
    with db.session() as s:
        s.execute(text("SELECT 1"))
    return {"status": "ok", "redis": bool(r.ping()), "queued": r.llen(queue.QUEUE)}


@app.post("/jobs", status_code=202)
def create_job(body: NewJob, r: RedisDep) -> dict:
    with db.session() as s:
        job = db.Job(text=body.text)
        s.add(job)
        s.commit()
    r.lpush(queue.QUEUE, job.id)
    return {"id": job.id, "status": "queued"}


@app.get("/jobs/{job_id}")
def get_job(job_id: str) -> dict:
    with db.session() as s:
        job = s.get(db.Job, job_id)
    if job is None:
        raise HTTPException(404, "job not found")
    return {"id": job.id, "status": job.status, "summary": job.summary}
