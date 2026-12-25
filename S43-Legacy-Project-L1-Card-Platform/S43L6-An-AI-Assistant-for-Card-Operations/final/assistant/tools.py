"""Read-only tools the card-operations assistant may use: the new interest service API and the project documents."""
from __future__ import annotations

import os
import re
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
DOCS = ["docs/06-business-rules-INTCALC.md", "docs/13-runbook-interest-service.md", "docs/10-data-migration-and-cutover.md"]
WORD = re.compile(r"[a-z0-9]+")
STOP = {"the", "a", "an", "is", "to", "of", "and", "for", "in", "how", "do", "i", "what", "why", "it", "on", "was", "my", "this", "be", "are", "with"}


def api_client() -> httpx.Client:
    if os.getenv("CARDOPS_API"):
        return httpx.Client(base_url=os.environ["CARDOPS_API"], timeout=10)
    from fastapi.testclient import TestClient          # in-process service (lab default)
    from service.api import app
    return TestClient(app)


def get_account(client, acct_id: int) -> dict | None:
    r = client.get(f"/accounts/{acct_id}")
    return r.json() if r.status_code == 200 else None


def interest_preview(client, acct_id: int) -> dict | None:
    r = client.get(f"/accounts/{acct_id}/interest-preview")
    return r.json() if r.status_code == 200 else None


def passages() -> list[dict]:
    out = []
    for rel in DOCS:
        p = ROOT / rel
        if not p.exists():
            continue
        head = ""
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.startswith("#"):
                head = line.lstrip("# ").strip()
            elif line.strip().startswith("|") and not set(line.strip()) <= set("|-: "):
                out.append({"source": f"{rel} > {head}", "text": line.strip()})
            elif line.strip() and not line.startswith("|"):
                out.append({"source": f"{rel} > {head}", "text": line.strip()})
    return out


def search_docs(query: str, k: int = 3) -> list[dict]:
    q = {w for w in WORD.findall(query.lower()) if w not in STOP}
    scored = sorted(((len(q & set(WORD.findall(p["text"].lower()))), i, p) for i, p in enumerate(passages())), key=lambda x: (-x[0], x[1]))
    return [p for s, _, p in scored if s > 0][:k]
