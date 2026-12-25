"""Summary API: a small AI-style service to containerize. The 'model' is extractive so it runs anywhere, offline."""
from __future__ import annotations

import os
import re

from fastapi import FastAPI
from pydantic import BaseModel, Field

VERSION = os.getenv("APP_VERSION", "1.0.0")
app = FastAPI(title="PaddyMaddy summary API", version=VERSION)


class Doc(BaseModel):
    text: str = Field(min_length=20, max_length=50_000)
    sentences: int = Field(default=2, ge=1, le=5)


def make_summary(text: str, n: int) -> str:
    para = max((p for p in text.split("\n\n") if p.strip()), key=len)
    return " ".join(re.split(r"(?<=[.!?])\s+", para.strip())[:n])


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": VERSION}


@app.post("/summarize")
def summarize(doc: Doc) -> dict:
    return {"summary": make_summary(doc.text, doc.sentences), "chars_in": len(doc.text)}
