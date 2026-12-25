"""Catalogue assistant API for back-office staff (FastAPI, Microsoft Entra ID sign-in).

    uvicorn assistant.app:app --port 9944
GET  /ask?q=...                  app role Catalog.Reader
POST /items/{id}/draft           app role Catalog.Editor: a description draft + guardrail findings (never saved here)
"""
from fastapi import Depends, FastAPI, HTTPException

from .auth import User, require_role
from .catalog import connect, items
from .writer import answer, draft, unsupported_claims

app = FastAPI(title="eShop catalogue assistant", version="1.0")


@app.get("/ask")
def ask(q: str, user: User = Depends(require_role("Catalog.Reader"))):
    return {**answer(q, items(connect())), "asked_by": user.name}


@app.post("/items/{item_id}/draft")
def make_draft(item_id: int, user: User = Depends(require_role("Catalog.Editor"))):
    item = next((i for i in items(connect()) if i["id"] == item_id), None)
    if not item:
        raise HTTPException(404, "item not found")
    text = draft(item)
    return {"item_id": item_id, "draft": text, "unsupported_claims": unsupported_claims(text, item), "status": "needs human review", "by": user.name}
