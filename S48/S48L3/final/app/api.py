"""Invoice API: upload -> extract/validate -> touchless posting or the human review queue -> SAP.

Run: uvicorn app.api:app --port 8000   (with the SAP mock on 8082: uvicorn sap_mock.mock_sap:app --port 8082)
The reviewer is taken from X-Reviewer here; in production it comes from the SSO token.
"""
from __future__ import annotations

import os
from pathlib import Path

import httpx
from fastapi import FastAPI, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from datetime import datetime, timedelta, timezone

from pydantic import BaseModel

from .audit import AuditLog
from .exceptions import DeadLetter, route_for, with_retries
from .extractors.docai import FixtureDocumentAI
from .models import Field
from .pipeline import ROOT, process
from .sap_client import SapClient, SapError, three_way_match
from .store import Queue
from .validate import validate


class Correction(BaseModel):
    fields: dict[str, str]


class Decision(BaseModel):
    reason: str = ""


def default_sap() -> SapClient:
    return SapClient(httpx.Client(base_url=os.getenv("SAP_BASE_URL", "http://127.0.0.1:8082"),
                                  auth=(os.getenv("SAP_USER", "ap.bot"), os.getenv("SAP_PASSWORD", "change-me-locally")), timeout=30))


def create_app(sap: SapClient | None = None, queue: Queue | None = None, inbox: Path | None = None, docai=None,
               audit: AuditLog | None = None, sleep=None, clock=lambda: datetime.now(timezone.utc)) -> FastAPI:
    sap = sap or default_sap()
    queue = queue or Queue(os.getenv("QUEUE_DB", ":memory:"))
    inbox = Path(inbox or os.getenv("INBOX", ROOT / "inbox"))
    inbox.mkdir(parents=True, exist_ok=True)
    docai = docai or FixtureDocumentAI(ROOT / "data" / "docai")
    audit = audit or AuditLog(os.getenv("AUDIT_LOG", ROOT / "audit" / "audit.jsonl"), clock=clock)
    retry_kw = {"sleep": sleep} if sleep else {}

    def to_exception(inv_id: int, codes: list[str], note: str, actor: str) -> None:
        r = route_for(codes)
        due = (clock() + timedelta(hours=r.sla_hours)).isoformat(timespec="minutes")
        queue.update(inv_id, status="review" if r.queue != "dead-letter" else "dead-letter", queue=r.queue, sla_due=due, note=note)
        audit.append("routed", actor, inv_id, queue=r.queue, owner=r.owner, codes=codes, sla_due=due)
    app = FastAPI(title="PaddyMaddy Invoice AI", version="1.1.0")
    app.add_middleware(CORSMiddleware, allow_origins=[os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")],
                       allow_methods=["*"], allow_headers=["*"])
    app.state.queue, app.state.sap, app.state.audit = queue, sap, audit

    def sap_context(res) -> tuple[dict, list, list]:
        inv = res.invoice
        supplier = sap.supplier_by_ein(inv.supplier_ein)
        po = sap.purchase_order(inv.po_number) if inv.po_number else None
        grs = sap.goods_receipts(inv.po_number) if po else []
        issues, matched = three_way_match(inv, supplier, po, grs)
        return {"supplier": supplier, "purchase_order": po, "goods_receipts": grs}, issues, matched

    def try_post(inv_id: int, reviewer: str | None) -> dict:
        res = queue.result(inv_id)
        if res.invoice is None or any(i.severity == "error" for i in res.issues):
            raise HTTPException(409, {"message": "fix the errors first", "issues": [i.model_dump() for i in res.issues]})
        if not res.invoice.po_number:
            raise HTTPException(409, {"message": "non-PO invoice: route to the cost-center approver"})
        ctx, issues, matched = sap_context(res)
        if issues:
            raise HTTPException(409, {"message": "three-way match failed", "issues": [i.model_dump() for i in issues]})
        doc = with_retries(lambda: sap.post_invoice(res.invoice, ctx["supplier"], ctx["purchase_order"], matched),
                           on_retry=lambda n, e: audit.append("retry", "system", inv_id, attempt=n, error=str(e)), **retry_kw)
        number = f"{doc['SupplierInvoice']}/{doc['FiscalYear']}"
        queue.update(inv_id, status="posted", sap_document=number, reviewer=reviewer, queue=None, sla_due=None)
        audit.append("posted", reviewer or "system", inv_id, sap_document=number, gross=str(res.invoice.total))
        return queue.get(inv_id)

    @app.post("/invoices", status_code=201)
    async def upload(file: UploadFile):
        name = Path(file.filename or "upload.pdf").name
        path = inbox / name
        path.write_bytes(await file.read())
        res = process(path, docai)
        inv_id = queue.add(name, res)
        audit.append("received", "system", inv_id, file=name, method=res.extraction.method, decision=res.decision,
                     min_confidence=res.min_confidence, codes=[i.code for i in res.issues])
        if res.decision == "auto":
            try:
                return try_post(inv_id, reviewer="touchless")
            except HTTPException as e:          # match failed: the owning team looks at it
                to_exception(inv_id, [i["code"] for i in e.detail.get("issues", [])] or ["NO_PO"], str(e.detail), "system")
            except SapError as e:               # SAP refused (duplicate, blocked supplier...)
                to_exception(inv_id, [e.code], str(e), "system")
            except DeadLetter as e:             # SAP down: park it for replay
                to_exception(inv_id, ["DEAD_LETTER"], str(e), "system")
                queue.update(inv_id, status="dead-letter", queue="dead-letter")
        else:
            to_exception(inv_id, [i.code for i in res.issues], "; ".join(i.message for i in res.issues), "system")
        return queue.get(inv_id)

    @app.get("/invoices")
    def list_invoices(status: str | None = None):
        return queue.list(status)

    @app.get("/invoices/{inv_id}")
    def get_invoice(inv_id: int):
        row = queue.get(inv_id) or _404()
        res = queue.result(inv_id)
        ctx, issues = ({}, [])
        if res.invoice:
            try:
                ctx, issues, _ = sap_context(res)
            except (SapError, httpx.HTTPError) as e:
                ctx = {"error": str(e)}
        return {**row, "sap": ctx, "match_issues": [i.model_dump() for i in issues]}

    @app.get("/invoices/{inv_id}/pdf")
    def pdf(inv_id: int):
        row = queue.get(inv_id) or _404()
        return FileResponse(inbox / row["file"], media_type="application/pdf")

    @app.put("/invoices/{inv_id}/fields")
    def correct(inv_id: int, body: Correction, x_reviewer: str = Header(...)):
        res = queue.result(inv_id)
        for k, v in body.fields.items():
            if k not in res.extraction.fields:
                raise HTTPException(400, f"unknown field {k}")
            res.extraction.fields[k] = Field(value=v, confidence=1.0, source=f"human:{x_reviewer}")
        before = {k: queue.result(inv_id).extraction.fields[k].value for k in body.fields}
        new = validate(res.extraction)
        queue.update(inv_id, result=new, reviewer=x_reviewer, status="review")
        audit.append("corrected", x_reviewer, inv_id, before=before, after=body.fields, remaining=[i.code for i in new.issues])
        return queue.get(inv_id)

    @app.post("/invoices/{inv_id}/approve")
    def approve(inv_id: int, x_reviewer: str = Header(...)):
        queue.get(inv_id) or _404()
        audit.append("approved", x_reviewer, inv_id)
        try:
            return try_post(inv_id, x_reviewer)
        except SapError as e:
            to_exception(inv_id, [e.code], str(e), x_reviewer)
            raise HTTPException(502, {"message": "SAP rejected the posting", "code": e.code, "detail": e.message})
        except DeadLetter as e:
            to_exception(inv_id, ["DEAD_LETTER"], str(e), x_reviewer)
            queue.update(inv_id, status="dead-letter", queue="dead-letter")
            raise HTTPException(503, {"message": "SAP unavailable; parked in the dead-letter queue"})

    @app.post("/invoices/{inv_id}/reject")
    def reject(inv_id: int, body: Decision, x_reviewer: str = Header(...)):
        queue.get(inv_id) or _404()
        queue.update(inv_id, status="rejected", reviewer=x_reviewer, note=body.reason, queue=None, sla_due=None)
        audit.append("rejected", x_reviewer, inv_id, reason=body.reason)
        return queue.get(inv_id)

    @app.post("/dead-letter/replay")
    def replay(x_reviewer: str = Header(...)):
        out = []
        for row in queue.list("dead-letter"):
            try:
                out.append(try_post(row["id"], x_reviewer)["status"])
            except (HTTPException, DeadLetter, SapError) as e:
                out.append(f"still failing: {e}")
        return {"replayed": len(out), "results": out}

    @app.get("/exceptions")
    def exceptions_summary():
        rows = [r for r in queue.list() if r["queue"]]
        now = clock().isoformat(timespec="minutes")
        summary: dict[str, dict] = {}
        for r in rows:
            s = summary.setdefault(r["queue"], {"open": 0, "overdue": 0})
            s["open"] += 1
            s["overdue"] += int(bool(r["sla_due"]) and r["sla_due"] < now)
        return summary

    @app.get("/audit/verify")
    def audit_verify():
        ok, bad = audit.verify()
        return {"ok": ok, "first_bad_record": bad, "records": len(audit.records())}

    return app


def _404():
    raise HTTPException(404, "invoice not found")


app = create_app()
