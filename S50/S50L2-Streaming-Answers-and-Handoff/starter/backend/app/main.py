"""Support platform API.  uvicorn app.main:app --port 8000   |   worker: python -m app.worker"""
from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

import redis
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from . import settings
from .db import Conversation, Message, init_db, make_engine
from .intents import detect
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
            s.add(Message(conversation=c, role="customer", text=body.text))
            intent = detect(body.text)
            if intent.name in CONFIRM:
                publish(r, intent.name, c.id, **intent.slots)
                reply = {"text": CONFIRM[intent.name].format(**intent.slots), "citations": [], "workflow": intent.name}
            else:
                reply = kb.answer(body.text)
            s.add(Message(conversation=c, role="bot", text=reply["text"], meta={k: v for k, v in reply.items() if k != "text"}))
            s.commit()
            return reply

    @app.get("/conversations/{cid}")
    def get(cid: int):
        with Session(engine) as s:
            c = conv_or_404(s, cid)
            return {"id": c.id, "status": c.status, "agent": c.agent,
                    "messages": [{"role": m.role, "text": m.text, "meta": m.meta} for m in c.messages]}

    return app


app = create_app()
