"""Claims API: intake -> work queue -> adjuster decisions -> integrations (through the claims-tools MCP server).
Run: uvicorn claims_api.app:app --port 8000"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import logging

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from mcp import Client
from pydantic import BaseModel

from claims_api.auth import HIGH_VALUE_USD, Actor, make_actor_dependency, mask_pii, require
from intake.graph import run as run_intake
from mcp_server.claims_tools import server as tools

ROOT = Path(__file__).resolve().parents[1]


class IntakeRequest(BaseModel):
    pack: str                       # a claim pack folder under data/claims (uploads land there in production)


class Decision(BaseModel):
    action: str                     # approve | route | reject
    reason: str
    route: str | None = None        # for action=route


log = logging.getLogger("claims")


async def tool(name: str, args: dict) -> str:
    async with Client(tools) as c:
        r = await c.call_tool(name, args)
        if r.is_error:
            raise HTTPException(502, f"{name} failed: {r.content[0].text}")
        sc = r.structured_content
        return sc["result"] if sc and "result" in sc else r.content[0].text


def create_app(db_path: str = ":memory:", actor=None) -> FastAPI:
    actor = actor or make_actor_dependency()
    db = sqlite3.connect(db_path, check_same_thread=False)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS claims (id TEXT PRIMARY KEY, tenant TEXT, policy_no TEXT, holder TEXT, route TEXT, status TEXT,
                  payable INTEGER, intake TEXT, decisions TEXT, siu_ticket TEXT, payment_doc TEXT, created TEXT)""")
    app = FastAPI(title="PaddyMaddy Claims API", version="1.0.0")
    app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["*"], allow_headers=["*"])
    app.state.db = db

    @app.middleware("http")
    async def access_log(request: Request, call_next):
        resp = await call_next(request)
        log.info(mask_pii(f"{request.method} {request.url.path} -> {resp.status_code}"))
        return resp

    def row(cid: str, a: Actor) -> sqlite3.Row:
        r = db.execute("SELECT * FROM claims WHERE id = ? AND tenant = ?", (cid, a.tenant)).fetchone()
        if r is None:
            raise HTTPException(404, "claim not found")
        return r

    def view(r: sqlite3.Row) -> dict:
        return {**dict(r), "intake": json.loads(r["intake"]), "decisions": json.loads(r["decisions"])}

    @app.post("/claims/intake", status_code=201)
    async def intake(req: IntakeRequest, a: Actor = Depends(actor)):
        require(a, "intake")
        res = run_intake(ROOT / "data" / "claims" / Path(req.pack).name)
        if res.tenant != a.tenant:
            raise HTTPException(403, f"policy {res.claim.policy_no} belongs to another business unit")
        n = db.execute("SELECT COUNT(*) FROM claims").fetchone()[0] + 1
        cid = f"MC-2026-{900000 + n}"
        pol = json.loads(await tool("lookup_policy", {"policy_no": res.claim.policy_no}))
        siu = await tool("refer_to_siu", {"claim_id": cid, "policy_no": res.claim.policy_no, "reasons": res.reasons}) if res.route == "siu" else None
        db.execute("INSERT INTO claims VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                   (cid, res.tenant, res.claim.policy_no, pol.get("holder", ""), res.route, "open", res.payable_estimate_usd,
                    res.model_dump_json(), "[]", siu, None, datetime.now(timezone.utc).isoformat(timespec="seconds")))
        db.commit()
        return view(row(cid, Actor(user="system", tenant=res.tenant)))

    @app.get("/claims")
    def list_claims(a: Actor = Depends(actor)):
        require(a, "read")
        return [{k: r[k] for k in ("id", "policy_no", "holder", "route", "status", "payable", "siu_ticket", "payment_doc")}
                for r in db.execute("SELECT * FROM claims WHERE tenant = ? ORDER BY id", (a.tenant,))]

    @app.get("/claims/{cid}")
    def get_claim(cid: str, a: Actor = Depends(actor)):
        require(a, "read")
        return view(row(cid, a))

    @app.post("/claims/{cid}/decision")
    async def decide(cid: str, d: Decision, a: Actor = Depends(actor)):
        r = row(cid, a)
        require(a, {"approve": "decide", "reject": "decide", "route": "route"}.get(d.action, "decide"))
        if d.action == "route" and r["route"] == "siu":
            require(a, "release_siu")
        if d.action == "approve" and r["payable"] > HIGH_VALUE_USD:
            require(a, "approve_high")
        if r["status"] != "open":
            raise HTTPException(409, f"claim is {r['status']}")
        decisions = json.loads(r["decisions"]) + [{"by": a.user, "action": d.action, "reason": d.reason, "route": d.route,
                                                    "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}]
        updates: dict = {"decisions": json.dumps(decisions)}
        if d.action == "route":
            updates["route"] = d.route
        elif d.action == "reject":
            updates["status"] = "rejected"
        elif d.action == "approve":
            if r["route"] == "siu":
                raise HTTPException(409, "SIU claims are approved only after the investigation (route it back first)")
            updates["payment_doc"] = await tool("post_payment", {"claim_id": cid, "payee": r["holder"], "amount_usd": r["payable"]})
            updates["status"] = "paid"
        else:
            raise HTTPException(400, "action must be approve, route or reject")
        db.execute("UPDATE claims SET " + ", ".join(f"{k} = ?" for k in updates) + " WHERE id = ?", (*updates.values(), cid))
        db.commit()
        return view(row(cid, a))

    @app.get("/claims/{cid}/legacy-status/{claim_no}")
    async def legacy_status(cid: str, claim_no: str, a: Actor = Depends(actor)):
        row(cid, a)
        return json.loads(await tool("claim_status", {"claim_no": claim_no}))

    return app


app = create_app()
