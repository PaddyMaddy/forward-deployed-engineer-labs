"""A stand-in for the knowledge-base search service (a separate system in real life). It can be made slow or flaky.

    uvicorn app.kb_service:app --port 8001
"""
from __future__ import annotations

import asyncio

from fastapi import FastAPI, HTTPException

app = FastAPI(title="KB search (stand-in)")
ARTICLES = {1: "How to reset your VPN profile", 2: "Payroll export: rerun steps", 3: "Replace a swollen laptop battery safely"}
state = {"fail_next": 0, "delay_s": 0.0, "calls": 0}


@app.get("/search")
async def search(q: str) -> dict:
    state["calls"] += 1
    if state["delay_s"]:
        await asyncio.sleep(state["delay_s"])
    if state["fail_next"] > 0:
        state["fail_next"] -= 1
        raise HTTPException(503, "temporarily unavailable")
    return {"query": q, "results": [{"id": i, "title": t} for i, t in ARTICLES.items() if q.lower() in t.lower()]}


@app.post("/_chaos")
def chaos(fail_next: int = 0, delay_s: float = 0.0) -> dict:
    state.update(fail_next=fail_next, delay_s=delay_s)
    return state
