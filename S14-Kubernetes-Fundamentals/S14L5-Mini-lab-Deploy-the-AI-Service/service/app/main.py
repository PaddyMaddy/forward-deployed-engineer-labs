"""PaddyMaddy AI triage service: a trained classifier behind FastAPI, built to run well on Kubernetes."""
from __future__ import annotations

import hmac
import json
import logging
import os
import time
from contextlib import asynccontextmanager
from pathlib import Path

import joblib
from fastapi import FastAPI, Header, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field

MODEL_DIR = Path(os.getenv("MODEL_DIR", "model"))
POD = os.getenv("POD_NAME", "local")
log = logging.getLogger("ai-triage")
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"), format="%(levelname)s %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.model = None
    app.state.metrics = {}
    delay = float(os.getenv("WARMUP_SECONDS", "0"))      # simulates a bigger model's load time
    if delay:
        time.sleep(delay)
    app.state.model = joblib.load(MODEL_DIR / "model.joblib")
    app.state.metrics = json.loads((MODEL_DIR / "metrics.json").read_text(encoding="utf-8"))
    log.info("model %s loaded on %s", app.state.metrics.get("model_version"), POD)
    yield


app = FastAPI(title="PaddyMaddy AI triage", version="1.0.0", lifespan=lifespan)


class Ticket(BaseModel):
    text: str = Field(min_length=3, max_length=4000)


class Prediction(BaseModel):
    queue: str
    confidence: float
    alternatives: dict[str, float]
    model_version: str
    pod: str


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/readyz")
def readyz(request: Request, response: Response) -> dict[str, str]:
    if request.app.state.model is None:
        response.status_code = 503
        return {"status": "loading-model"}
    return {"status": "ready"}


@app.get("/version")
def version(request: Request) -> dict:
    return {"pod": POD, **request.app.state.metrics}


@app.post("/triage", response_model=Prediction)
def triage(ticket: Ticket, request: Request, authorization: str | None = Header(default=None)) -> Prediction:
    token = os.getenv("API_TOKEN")
    if token and not hmac.compare_digest((authorization or "").removeprefix("Bearer ").strip(), token):
        raise HTTPException(status_code=401, detail="missing or wrong bearer token")
    model = request.app.state.model
    proba = model.predict_proba([ticket.text])[0]
    ranked = sorted(zip(model.classes_, proba), key=lambda kv: kv[1], reverse=True)
    return Prediction(queue=ranked[0][0], confidence=round(float(ranked[0][1]), 3),
                      alternatives={q: round(float(p), 3) for q, p in ranked[1:3]},
                      model_version=request.app.state.metrics.get("model_version", "?"), pod=POD)


@app.get("/work")
def work(ms: int = Query(default=50, ge=1, le=2000)) -> dict[str, int | str]:
    """CPU work for the autoscaling test (about `ms` milliseconds per request)."""
    end, n = time.perf_counter() + ms / 1000, 0
    while time.perf_counter() < end:
        n += 1
    return {"pod": POD, "loops": n}
