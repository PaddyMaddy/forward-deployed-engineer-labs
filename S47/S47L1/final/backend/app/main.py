"""Knowledge copilot API: ingest with ACLs, hybrid retrieval, cited answers, abstention.

Run:  uvicorn app.main:app --port 8000      (from the backend/ folder)
Auth: this version uses DEV headers (X-User, X-Tenant, X-Groups) to stand in for the signed-in user; the SSO step replaces them
      with a validated Entra ID token. Never deploy dev headers.
"""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException

from .answer import Answerer, ExtractiveFakeLLM
from .embeddings import HashingEmbedder
from .ingest import load_folder
from .models import Answer, AskRequest, Principal
from .retrieval import hybrid_search
from .store import InMemoryStore

DATA = Path(os.getenv("POLICY_DIR", Path(__file__).resolve().parents[2] / "data" / "policies"))


def dev_principal(x_user: str = Header(...), x_tenant: str = Header(...), x_groups: str = Header("all-staff"),
                  x_roles: str = Header("")) -> Principal:
    return Principal(user=x_user, tenant=x_tenant, groups=[g.strip() for g in x_groups.split(",") if g.strip()],
                     roles=[r.strip() for r in x_roles.split(",") if r.strip()])


def create_app(embedder=None, llm=None, store=None, data_dir: Path | None = DATA) -> FastAPI:
    embedder = embedder or HashingEmbedder()
    store = store or InMemoryStore(embedder)
    answerer = Answerer(llm or ExtractiveFakeLLM())

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if data_dir:
            store.upsert(load_folder(data_dir))
        yield

    app = FastAPI(title="PaddyMaddy Knowledge Copilot", version="1.0.0", lifespan=lifespan)
    app.state.store, app.state.embedder, app.state.answerer = store, embedder, answerer

    @app.get("/health")
    def health():
        return {"status": "ok", "chunks": len(store.chunks)}

    @app.post("/ingest")
    def ingest(p: Principal = Depends(dev_principal)):
        if "kb-admin" not in p.roles:
            raise HTTPException(403, "kb-admin role required")
        return {"chunks": store.upsert(load_folder(data_dir))}

    @app.get("/documents")
    def documents(p: Principal = Depends(dev_principal)):
        return store.documents(p)

    @app.post("/ask", response_model=Answer)
    def ask(req: AskRequest, p: Principal = Depends(dev_principal)):
        hits = hybrid_search(store, embedder, p, req.question, k=req.top_k, doc_filter=req.doc_filter)
        return answerer.answer(req.question, hits)

    return app


app = create_app()
