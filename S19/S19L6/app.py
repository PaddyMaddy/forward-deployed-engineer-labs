"""Knowledge API with citations, abstention, permission filters and incremental indexing.
Run: uvicorn app:app --port 8000      Try: curl -s localhost:8000/ask -H "X-User: maddy@paddymaddy.com" \
     -H "content-type: application/json" -d '{"question": "What is the salary band for a senior engineer?"}'"""
from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

from answer import ABSTAIN, build_prompt, check_citations, offline_rules
from embeddings import HashingEmbeddings
from fake_llm import get_chat_model
from indexer import summary, sync
from relevance import MIN_RELEVANCE, RelevanceGate
from store import get_store

HERE = Path(__file__).parent
USERS = json.loads((HERE / "data" / "users.json").read_text())

app = FastAPI(title="PaddyMaddy Knowledge API", version="1.0.0")
emb, store, gate, llm = HashingEmbeddings(), get_store(), RelevanceGate(), get_chat_model(offline_rules)
sync(store)


class Ask(BaseModel):
    question: str


class Source(BaseModel):
    n: int
    doc_id: str
    title: str
    updated: str
    chunk_id: str
    relevance: float


class Answer(BaseModel):
    answer: str
    abstained: bool
    sources: list[Source]


def groups_of(user: str) -> list[str]:
    # In production the identity comes from your SSO token (OIDC / Entra ID groups), never from a plain header.
    if user not in USERS:
        raise HTTPException(status_code=401, detail="unknown user")
    return USERS[user]["groups"]


@app.get("/health")
def health():
    return {"status": "ok", "chunks": len(store.ids_with_sha())}


@app.post("/ask", response_model=Answer)
def ask(body: Ask, x_user: str = Header(...)):
    hits = store.search(emb.embed_query(body.question), k=6, groups=groups_of(x_user))
    scores = gate.scores(body.question, [c.text for c, _ in hits])
    relevant = sorted(((c, s) for (c, _), s in zip(hits, scores) if s >= MIN_RELEVANCE), key=lambda x: -x[1])[:3]
    if not relevant:
        return Answer(answer=ABSTAIN, abstained=True, sources=[])
    sources = [{"text": c.text, **c.meta} for c, _ in relevant]
    reply = llm.invoke(build_prompt(body.question, sources)).content
    text, cited = check_citations(reply, len(sources))
    if not cited:
        return Answer(answer=ABSTAIN, abstained=True, sources=[])
    return Answer(answer=text, abstained=False, sources=[
        Source(n=n, doc_id=relevant[n - 1][0].meta["doc_id"], title=relevant[n - 1][0].meta["title"],
               updated=relevant[n - 1][0].meta["updated"], chunk_id=relevant[n - 1][0].id, relevance=round(relevant[n - 1][1], 3))
        for n in cited])


@app.post("/reindex")
def reindex(x_user: str = Header(...)):
    if "it" not in groups_of(x_user):
        raise HTTPException(status_code=403, detail="only IT may re-index")
    return {"result": summary(sync(store))}
