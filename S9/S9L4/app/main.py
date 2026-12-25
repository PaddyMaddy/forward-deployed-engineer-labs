"""Dependency injection, middleware, and an LLM chain served as API endpoints (invoke, batch, stream).

    fastapi dev app/main.py        ->  http://127.0.0.1:8000/docs

History: LangServe (add_routes) used to generate such endpoints; it is deprecated and LangChain points to
LangSmith Deployment for agents. For a chain inside your own service, plain FastAPI endpoints like these are the norm.
"""
from __future__ import annotations

import logging
from collections.abc import AsyncIterable

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.sse import EventSourceResponse, ServerSentEvent
from pydantic import BaseModel, Field

from app.config import get_settings
from app.deps import Agent, Chain, Page, RequestId, Store
from app.middleware import RequestContextMiddleware
from app.models import Ticket, TicketCreate, TicketPage

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
app = FastAPI(title="PaddyMaddy Ticket API", version="2.1.0")
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(CORSMiddleware, allow_origins=list(get_settings().cors_origins), allow_methods=["GET", "POST"],
                   allow_headers=["Content-Type", "X-Agent", "X-Request-ID"], expose_headers=["X-Request-ID"])
app.add_middleware(RequestContextMiddleware)          # added last = runs first (outermost)


class SummaryIn(BaseModel):
    title: str = Field(min_length=5, max_length=200)
    description: str = Field(default="", max_length=5000)


class SummaryOut(BaseModel):
    summary: str
    request_id: str


@app.post("/v1/tickets", status_code=201, response_model=Ticket)
def create(data: TicketCreate, store: Store, agent: Agent) -> Ticket:
    return store.create(data)


@app.get("/v1/tickets", response_model=TicketPage)
def list_tickets(store: Store, page: Page) -> TicketPage:
    items, total = store.list(None, page.limit, page.offset)
    return TicketPage(items=items, total=total, limit=page.limit, offset=page.offset)


@app.post("/v1/summarize", response_model=SummaryOut)
async def summarize(body: SummaryIn, chain: Chain, rid: RequestId) -> SummaryOut:
    return SummaryOut(summary=await chain.ainvoke(body.model_dump()), request_id=rid)


@app.post("/v1/summarize/batch", response_model=list[str])
async def summarize_batch(bodies: list[SummaryIn], chain: Chain) -> list[str]:
    if len(bodies) > 20:
        raise HTTPException(413, "At most 20 tickets per batch")
    return await chain.abatch([b.model_dump() for b in bodies], config={"max_concurrency": 5})


@app.post("/v1/summarize/stream", response_class=EventSourceResponse)
async def summarize_stream(body: SummaryIn, chain: Chain) -> AsyncIterable[ServerSentEvent]:
    """Tokens as Server-Sent Events while the model writes; a final 'done' event."""
    async for token in chain.astream(body.model_dump()):
        if token:                                               # skip empty chunks some models send at the end
            yield ServerSentEvent(data={"token": token}, event="token")
    yield ServerSentEvent(data={"finished": True}, event="done")


@app.get("/v1/tickets/{ticket_id}/summary", response_model=SummaryOut)
async def ticket_summary(ticket_id: int, store: Store, chain: Chain, rid: RequestId) -> SummaryOut:
    t = store.get(ticket_id)
    if t is None:
        raise HTTPException(404, "Ticket not found")
    return SummaryOut(summary=await chain.ainvoke({"title": t.title, "description": t.description or ""}), request_id=rid)
