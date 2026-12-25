"""Claims facade: the single front door for claim status (strangler fig).

Modes per capability (config/flags.json): legacy | shadow | canary | new
- shadow: answer from CLM-1998, call the new service too, compare, record the difference (never shown to the caller)
- canary: a stable share of claims (hash bucket) answered by the new service, the rest by CLM-1998
- new:    the new service answers; CLM-1998 is the fallback if the new service fails
The legacy adapter is an anti-corruption layer: fixed-width text in, the same JSON contract as the new service out.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Response

ROOT = Path(__file__).resolve().parents[1]
CODES = json.loads((ROOT / "config" / "status_codes.json").read_text(encoding="utf-8"))
LEGACY_CODES = {"01": "registered", "03": "under_review", "04": "under_investigation", "05": "payment_pending",
                "06": "settled", "07": "closed_without_payment"}       # agreed with the CLM-1998 team in discovery


def parse_legacy(line: str) -> dict:
    u = line[16:24]
    return {"claim_no": line[0:14].strip(), "status": LEGACY_CODES[line[14:16]], "updated": f"{u[:4]}-{u[4:6]}-{u[6:]}",
            "stage": line[24:44].strip().title(), "reserve_usd": int(line[44:53])}


def bucket(claim_no: str) -> int:
    return int(hashlib.sha256(claim_no.encode()).hexdigest(), 16) % 100


def create_app(legacy: httpx.AsyncClient, new: httpx.AsyncClient, flags_path: Path = ROOT / "config" / "flags.json",
               parity_log: Path = ROOT / "parity" / "parity.jsonl") -> FastAPI:
    app = FastAPI(title="Claims facade")
    parity_log.parent.mkdir(parents=True, exist_ok=True)

    async def from_legacy(no: str) -> dict:
        r = await legacy.get("/clm/status", params={"claim": no})
        if r.status_code == 404:
            raise HTTPException(404, "claim not found")
        r.raise_for_status()
        return parse_legacy(r.text)

    async def from_new(no: str) -> dict:
        r = await new.get(f"/v1/claims/{no}/status")
        if r.status_code == 404:
            raise HTTPException(404, "claim not found")
        r.raise_for_status()
        return r.json()

    @app.get("/claims/{no}/status")
    async def status(no: str, response: Response):
        flag = json.loads(flags_path.read_text(encoding="utf-8"))["claim_status"]
        mode = flag["mode"]
        if mode == "canary":
            mode = "new" if bucket(no) < flag.get("new_percent", 0) else "legacy"
        if mode == "new":
            try:
                body, source = await from_new(no), "new"
            except HTTPException:
                raise
            except Exception:
                body, source = await from_legacy(no), "legacy-fallback"
        else:
            body, source = await from_legacy(no), "legacy"
            if mode == "shadow":
                try:
                    other = await from_new(no)
                    diff = {k: [body[k], other.get(k)] for k in body if body[k] != other.get(k)}
                except Exception as e:  # noqa: BLE001
                    diff = {"error": str(e)}
                with parity_log.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "claim_no": no, "match": not diff, "diff": diff}) + "\n")
        response.headers["X-Served-By"] = source
        return body

    return app
