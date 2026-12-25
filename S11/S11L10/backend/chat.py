"""Chat backend that streams an answer with citations as Server-Sent Events (SSE).

The "model" here is a small extractive answerer over a sample knowledge base, so the demo runs offline and gives the
same answer every time. Swap generate() for a real LLM call (stream=True) without changing the event format:

  event: sources   data: [{"n": 1, "id": "KB...", "title": "...", "url": "..."}]
  event: token     data: {"text": "..."}          (many)
  event: done      data: {"citations": [1, 2]}
  event: error     data: {"message": "..."}

Run: uvicorn backend.chat:app --port 8000
"""
from __future__ import annotations

import asyncio
import json
import os
import re
from collections.abc import AsyncIterator
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

KB = json.loads((Path(__file__).parent / "kb.json").read_text(encoding="utf-8"))
STOP = set("a an and are at be by can do does for from how i if in is it my of on or the to what when why with you your".split())
DELAY = float(os.getenv("CHAT_TOKEN_DELAY", "0.03"))

app = FastAPI(title="PaddyMaddy KB chat (sample)", version="1.0.0")


class Ask(BaseModel):
    question: str = Field(min_length=3, max_length=500)


def words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9-]+", text.lower()) if w not in STOP}


def retrieve(question: str, k: int = 2) -> list[dict]:
    q = words(question)
    scored = sorted(((len(q & words(d["title"] + " " + d["text"])), d) for d in KB), key=lambda x: -x[0])
    return [d for score, d in scored[:k] if score >= 2]


def generate(question: str, docs: list[dict]) -> str:
    """Extractive answer: the 3 best sentences of the best source, the best sentence of the next; each cited with [n]."""
    if not docs:
        return "I could not find this in the PaddyMaddy knowledge base. Please raise a ticket so the service desk can help."
    q = words(question)
    parts = []
    for n, d in enumerate(docs, 1):
        sentences = re.split(r"(?<=\.)\s+", d["text"])
        best = sorted(sentences, key=lambda s: -len(q & words(s)))[:3 if n == 1 else 1]
        parts.append(" ".join(s for s in sentences if s in best) + f" [{n}]")
    return " ".join(parts)


def sse(event: str, data: object) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


async def stream_answer(question: str) -> AsyncIterator[str]:
    docs = retrieve(question)
    yield sse("sources", [{"n": n, "id": d["id"], "title": d["title"], "url": d["url"]} for n, d in enumerate(docs, 1)])
    if "simulate error" in question.lower():
        yield sse("token", {"text": "Let me check "})
        yield sse("error", {"message": "The model provider timed out. Please try again."})
        return
    answer = generate(question, docs)
    for token in re.findall(r"\S+\s*", answer):
        yield sse("token", {"text": token})
        await asyncio.sleep(DELAY)
    yield sse("done", {"citations": sorted({int(n) for n in re.findall(r"\[(\d+)\]", answer)})})


@app.post("/api/chat")
async def chat(body: Ask) -> StreamingResponse:
    return StreamingResponse(stream_answer(body.question), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})   # no proxy buffering
