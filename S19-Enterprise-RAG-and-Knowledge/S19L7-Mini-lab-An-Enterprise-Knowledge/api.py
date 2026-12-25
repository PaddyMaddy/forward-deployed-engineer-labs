"""HTTP API of the copilot. Run: uvicorn api:app --port 8000   (docs at http://localhost:8000/docs)"""
import json
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

from copilot import Copilot

USERS = json.loads((Path(__file__).parent / "data" / "users.json").read_text())
app = FastAPI(title="PaddyMaddy Knowledge Copilot", version="1.0.0")
copilot = Copilot()


class Ask(BaseModel):
    question: str


def groups_of(user: str) -> list[str]:
    if user not in USERS:                        # production: groups come from the SSO token, not a header
        raise HTTPException(status_code=401, detail="unknown user")
    return USERS[user]["groups"]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask(body: Ask, x_user: str = Header(...)):
    return copilot.ask(body.question, groups_of(x_user))


@app.post("/reindex")
def reindex(x_user: str = Header(...)):
    if "it" not in groups_of(x_user):
        raise HTTPException(status_code=403, detail="only IT may re-index")
    return {k: len(v) for k, v in copilot.reindex().items()}
