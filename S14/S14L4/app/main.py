"""PaddyMaddy triage API: the small AI service we run on Kubernetes in this section.

Configuration comes from the environment, so Kubernetes can inject it:
  MODEL_NAME, WARMUP_SECONDS, LOG_LEVEL  <- ConfigMap
  API_TOKEN                              <- Secret (optional; when set, /triage needs "Authorization: Bearer <token>")
  POD_NAME                               <- Downward API (shows which replica answered)
"""
from __future__ import annotations

import hmac
import logging
import os
import time

from fastapi import FastAPI, Header, HTTPException, Query, Response
from pydantic import BaseModel, Field

APP_VERSION = "1.0.0"
MODEL_NAME = os.getenv("MODEL_NAME", "keyword-v1")
API_TOKEN = os.getenv("API_TOKEN") or None
POD = os.getenv("POD_NAME", "local")
WARMUP = float(os.getenv("WARMUP_SECONDS", "0"))
STARTED = time.monotonic()
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"), format="%(levelname)s %(message)s")
log = logging.getLogger("triage")

RULES: dict[str, tuple[str, ...]] = {
    "network": ("vpn", "wifi", "network", "dns", "latency", "internet"),
    "access": ("password", "login", "mfa", "locked", "access", "sso"),
    "hardware": ("laptop", "printer", "battery", "screen", "keyboard", "monitor"),
    "billing": ("invoice", "payment", "refund", "billing", "charge"),
}

app = FastAPI(title="PaddyMaddy triage API", version=APP_VERSION)


class Ticket(BaseModel):
    text: str = Field(min_length=3, max_length=2000)


class Triage(BaseModel):
    queue: str
    confidence: float
    model: str
    pod: str


def classify(text: str) -> tuple[str, float]:
    words = text.lower()
    scores = {q: sum(w in words for w in kws) for q, kws in RULES.items()}
    queue, hits = max(scores.items(), key=lambda kv: kv[1])
    if hits == 0:
        return "general", 0.30
    return queue, round(min(0.55 + 0.15 * hits, 0.95), 2)


@app.get("/healthz")
def healthz() -> dict[str, str]:
    """Liveness: the process is alive and can answer. Never checks downstream systems."""
    return {"status": "ok"}


@app.get("/readyz")
def readyz(response: Response) -> dict[str, str]:
    """Readiness: only send traffic once warm-up (model load) has finished."""
    if time.monotonic() - STARTED < WARMUP:
        response.status_code = 503
        return {"status": "warming-up"}
    return {"status": "ready"}


@app.get("/version")
def version() -> dict[str, str]:
    return {"version": APP_VERSION, "model": MODEL_NAME, "pod": POD}


@app.post("/triage", response_model=Triage)
def triage(ticket: Ticket, authorization: str | None = Header(default=None)) -> Triage:
    if API_TOKEN is not None:
        sent = (authorization or "").removeprefix("Bearer ").strip()
        if not hmac.compare_digest(sent, API_TOKEN):
            raise HTTPException(status_code=401, detail="missing or wrong bearer token")
    queue, conf = classify(ticket.text)
    log.info("triage queue=%s conf=%.2f pod=%s", queue, conf, POD)
    return Triage(queue=queue, confidence=conf, model=MODEL_NAME, pod=POD)


@app.get("/work")
def work(ms: int = Query(default=50, ge=1, le=2000)) -> dict[str, int | str]:
    """Burns CPU for about `ms` milliseconds: lets us drive the autoscaler with real load."""
    end = time.perf_counter() + ms / 1000
    n = 0
    while time.perf_counter() < end:
        n += 1
    return {"pod": POD, "loops": n}
