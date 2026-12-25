"""Support platform API (streaming answers + hand-off to human agents).  uvicorn app.main:app --port 8000   |   worker: python -m app.worker"""
from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

import redis
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from . import settings, telemetry
from .db import Conversation, Message, init_db, make_engine
from .handoff import enqueue, queue, reason_for
from .intents import detect
from .streaming import sse, stream_words
from .kb import HelpCenter, load
from .workflows import publish

HELP = Path(__file__).resolve().parents[2] / "data" / "help"
CONFIRM = {"refund": "I've started your refund request for {order_id}. One moment...",
           "cancel_subscription": "I've asked to cancel your Plus subscription. One moment...",
           "change_address": "Checking whether the address of {order_id} can still be changed..."}


class NewConversation(BaseModel):
    customer_email: EmailStr


class CustomerMessage(BaseModel):
    text: str


class AgentAction(BaseModel):
    agent: str
    text: str = ""


def create_app(engine=None, r=None) -> FastAPI:
    engine = engine or make_engine(settings.DATABASE_URL)
    if r is None and settings.REDIS_URL.startswith("fakeredis"):     # no Redis on this machine: in-process stand-in
        import fakeredis
        r = fakeredis.FakeRedis()
    r = r or redis.Redis.from_url(settings.REDIS_URL)
    kb = HelpCenter(load(HELP))

    @asynccontextmanager
    async def lifespan(app):
        init_db(engine)
        yield

    app = FastAPI(title="PaddyMaddy Support", version="1.0.0", lifespan=lifespan)
    app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["*"], allow_headers=["*"])
    app.state.engine, app.state.redis, app.state.kb = engine, r, kb
    telemetry.setup(app)

    def conv_or_404(s: Session, cid: int) -> Conversation:
        c = s.get(Conversation, cid)
        if c is None:
            raise HTTPException(404, "conversation not found")
        return c

    @app.get("/health")
    def health():
        return {"status": "ok", "redis": bool(r.ping())}

    @app.post("/conversations", status_code=201)
    def start(body: NewConversation):
        with Session(engine) as s:
            c = Conversation(customer_email=body.customer_email)
            s.add(c)
            s.add(Message(conversation=c, role="bot", text="Hi! I'm the PaddyMaddy assistant. Ask me anything, or tell me your order number."))
            s.commit()
            return {"id": c.id, "status": c.status}

    @app.post("/conversations/{cid}/messages")
    def say(cid: int, body: CustomerMessage):
        with Session(engine) as s:
            c = conv_or_404(s, cid)
            reply = decide(s, c, body.text)
            if not reply.get("silent"):
                s.add(Message(conversation=c, role="bot", text=reply["text"], meta={k: v for k, v in reply.items() if k != "text"}))
            s.commit()
            return reply

    def decide(s: Session, c: Conversation, text: str) -> dict:
        """One customer turn: store it, then hand off, trigger a workflow or answer from the help center."""
        s.add(Message(conversation=c, role="customer", text=text))
        if c.status in ("handoff", "agent"):
            return {"text": "", "silent": True}                  # a human owns the chat now; the bot stays quiet
        intent = detect(text)
        if intent.name in CONFIRM:
            publish(r, intent.name, c.id, **intent.slots)
            return {"text": CONFIRM[intent.name].format(**intent.slots), "citations": [], "workflow": intent.name}
        with telemetry.tracer().start_as_current_span("rag.answer") as span:
            reply = kb.answer(text)
            span.set_attributes({"rag.found": reply["found"], "rag.citations": [x["doc"] for x in reply["citations"]]})
        c.misses = 0 if reply["found"] else c.misses + 1
        why = reason_for(intent.name, text, c.misses)
        if why:
            c.status = "handoff"
            enqueue(r, c.id, why, "high" if "upset" in why else "normal")
            return {"text": "I'm connecting you with a member of our support team. They'll see this whole chat.", "handoff": why, "citations": []}
        return reply

    @app.post("/conversations/{cid}/stream")
    async def stream(cid: int, body: CustomerMessage):
        with Session(engine) as s:
            c = conv_or_404(s, cid)
            reply = decide(s, c, body.text)
            if not reply.get("silent"):
                s.add(Message(conversation=c, role="bot", text=reply["text"], meta={k: v for k, v in reply.items() if k != "text"}))
            s.commit()

        async def events():
            if reply.get("silent"):
                yield sse("waiting", {"status": "with_agent"})
                return
            async for tok in stream_words(reply["text"]):
                yield sse("token", tok)
            yield sse("done", {k: v for k, v in reply.items() if k != "text"})
        return StreamingResponse(events(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    @app.get("/agent/queue")
    def agent_queue():
        with Session(engine) as s:
            waiting = {c.id for c in s.query(Conversation).filter(Conversation.status == "handoff")}
        return [q for q in queue(r) if int(q["conversation_id"]) in waiting]

    @app.post("/agent/conversations/{cid}/claim")
    def claim(cid: int, body: AgentAction):
        with Session(engine) as s:
            c = conv_or_404(s, cid)
            if c.status != "handoff":
                raise HTTPException(409, f"conversation is '{c.status}', not waiting")
            c.status, c.agent = "agent", body.agent
            s.add(Message(conversation=c, role="system", text=f"{body.agent.split('@')[0].title()} from PaddyMaddy support joined the chat."))
            s.commit()
            return {"id": c.id, "status": c.status, "agent": c.agent}

    @app.post("/agent/conversations/{cid}/reply")
    def agent_reply(cid: int, body: AgentAction):
        with Session(engine) as s:
            c = conv_or_404(s, cid)
            if c.status != "agent" or c.agent != body.agent:
                raise HTTPException(409, "claim the conversation first")
            s.add(Message(conversation=c, role="agent", text=body.text))
            s.commit()
            return {"ok": True}

    @app.post("/agent/conversations/{cid}/close")
    def close(cid: int, body: AgentAction):
        with Session(engine) as s:
            c = conv_or_404(s, cid)
            c.status = "closed"
            s.commit()
            return {"id": c.id, "status": c.status}

    @app.get("/conversations/{cid}")
    def get(cid: int):
        with Session(engine) as s:
            c = conv_or_404(s, cid)
            return {"id": c.id, "status": c.status, "agent": c.agent,
                    "messages": [{"role": m.role, "text": m.text, "meta": m.meta} for m in c.messages]}

    return app


app = create_app()
