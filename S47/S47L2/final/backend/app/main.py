"""Knowledge copilot API: ingest with ACLs, hybrid retrieval, cited answers, abstention.

Run:  uvicorn app.main:app --port 8000      (from the backend/ folder)
Auth: AUTH_MODE=entra (default): a validated Entra ID bearer token (app/auth.py).
      AUTH_MODE=dev: the dev headers (X-User, X-Tenant, X-Groups), for local work only. Never deploy dev mode.
"""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from .answer import Answerer, ExtractiveFakeLLM
from .auth import EntraTokenVerifier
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


def create_app(embedder=None, llm=None, store=None, data_dir: Path | None = DATA, auth_mode: str | None = None,
               verifier: EntraTokenVerifier | None = None) -> FastAPI:
    auth_mode = auth_mode or os.getenv("AUTH_MODE", "entra")
    verifier = verifier or (EntraTokenVerifier() if auth_mode == "entra" else None)

    def principal(request: Request, authorization: str | None = Header(None)) -> Principal:
        if auth_mode == "dev":
            h = request.headers
            if "x-user" not in h or "x-tenant" not in h:
                raise HTTPException(401, "dev mode: send X-User and X-Tenant")
            return dev_principal(h["x-user"], h["x-tenant"], h.get("x-groups", "all-staff"), h.get("x-roles", ""))
        if not authorization or not authorization.lower().startswith("bearer "):
            raise HTTPException(401, "bearer token required", headers={"WWW-Authenticate": "Bearer"})
        return verifier.verify(authorization[7:])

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
    app.add_middleware(CORSMiddleware, allow_origins=[os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")],
                       allow_methods=["GET", "POST"], allow_headers=["Authorization", "Content-Type", "X-User", "X-Tenant", "X-Groups"])

    @app.get("/health")
    def health():
        return {"status": "ok", "chunks": len(store.chunks)}

    @app.post("/ingest")
    def ingest(p: Principal = Depends(principal)):
        if "kb-admin" not in p.roles:
            raise HTTPException(403, "kb-admin role required")
        return {"chunks": store.upsert(load_folder(data_dir))}

    @app.get("/documents")
    def documents(p: Principal = Depends(principal)):
        return store.documents(p)

    @app.get("/me")
    def me(p: Principal = Depends(principal)):
        return p

    @app.post("/ask", response_model=Answer)
    def ask(req: AskRequest, p: Principal = Depends(principal)):
        hits = hybrid_search(store, embedder, p, req.question, k=req.top_k, doc_filter=req.doc_filter)
        return answerer.answer(req.question, hits)

    return app


app = create_app()
