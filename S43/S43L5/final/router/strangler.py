"""Strangler-fig router in front of the interest capability.

    uvicorn router.strangler:app --port 9962
Every response says which path served it (header X-Served-By). Shadow mode compares both paths and logs differences
to out/shadow-diffs.jsonl without changing what the caller gets. Change routing.yaml and call POST /admin/reload.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml
from fastapi import FastAPI, Response
from fastapi.testclient import TestClient

from service.api import app as new_service

from . import legacy_adapter

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "router" / "routing.yaml"
DIFFS = ROOT / "out" / "shadow-diffs.jsonl"
app = FastAPI(title="interest strangler router")
state = {"cfg": yaml.safe_load(CONFIG.read_text())}
new_client = TestClient(new_service)          # in-process here; an HTTP call to the new service in production


def bucket(acct_id: int) -> int:
    """Stable 0-99 bucket per account, so an account does not flip between paths on each call."""
    return int(hashlib.sha256(str(acct_id).encode()).hexdigest(), 16) % 100


def choose(acct_id: int, cfg: dict) -> str:
    if acct_id in cfg.get("allowlist", []):
        return "new"
    mode = cfg["mode"]
    if mode == "canary":
        return "new" if bucket(acct_id) < cfg["canary_percent"] else "legacy"
    return {"legacy": "legacy", "shadow": "legacy", "new": "new"}[mode]


def from_new(acct_id: int) -> dict:
    body = new_client.get(f"/accounts/{acct_id}/interest-preview").json()
    return {"acct_id": acct_id, "amounts": [l["interest"] for l in body["lines"] if l["annual_rate"] != "0.00"],
            "total_interest": body["total_interest"], "source": "new service"}


@app.get("/accounts/{acct_id}/interest-preview")
def preview(acct_id: int, response: Response):
    cfg = state["cfg"]
    path = choose(acct_id, cfg)
    body = from_new(acct_id) if path == "new" else legacy_adapter.preview(acct_id)
    if cfg["mode"] == "shadow" and path == "legacy":
        other = from_new(acct_id)
        if (other["amounts"], other["total_interest"]) != (body["amounts"], body["total_interest"]):
            DIFFS.parent.mkdir(exist_ok=True)
            with DIFFS.open("a") as fh:
                fh.write(json.dumps({"acct_id": acct_id, "legacy": body, "new": other}) + "\n")
    response.headers["X-Served-By"] = body["source"]
    return body


@app.post("/admin/reload")
def reload():
    state["cfg"] = yaml.safe_load(CONFIG.read_text())
    return state["cfg"]
