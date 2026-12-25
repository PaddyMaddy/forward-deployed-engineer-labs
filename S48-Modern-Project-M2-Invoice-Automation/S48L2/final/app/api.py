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
from pydantic import BaseModel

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


def create_app(sap: SapClient | None = None, queue: Queue | None = None, inbox: Path | None = None, docai=None) -> FastAPI:
    sap = sap or default_sap()
    queue = queue or Queue(os.getenv("QUEUE_DB", ":memory:"))
    inbox = Path(inbox or os.getenv("INBOX", ROOT / "inbox"))
    inbox.mkdir(parents=True, exist_ok=True)
    docai = docai or FixtureDocumentAI(ROOT / "data" / "docai")
    app = FastAPI(title="PaddyMaddy Invoice AI", version="1.1.0")
    app.add_middleware(CORSMiddleware, allow_origins=[os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")],
                       allow_methods=["*"], allow_headers=["*"])
    app.state.queue, app.state.sap = queue, sap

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
        doc = sap.post_invoice(res.invoice, ctx["supplier"], ctx["purchase_order"], matched)
        queue.update(inv_id, status="posted", sap_document=f"{doc['SupplierInvoice']}/{doc['FiscalYear']}", reviewer=reviewer)
        return queue.get(inv_id)

    @app.post("/invoices", status_code=201)
    async def upload(file: UploadFile):
        name = Path(file.filename or "upload.pdf").name
        path = inbox / name
        path.write_bytes(await file.read())
        res = process(path, docai)
        inv_id = queue.add(name, res)
        if res.decision == "auto":
            try:
                return try_post(inv_id, reviewer="touchless")
            except HTTPException as e:          # match failed: a human looks at it
                queue.update(inv_id, status="review", note=str(e.detail))
            except SapError as e:               # SAP refused (duplicate, blocked supplier...): a human looks at it
                queue.update(inv_id, status="review", note=str(e))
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
        new = validate(res.extraction)
        queue.update(inv_id, result=new, reviewer=x_reviewer, status="review")
        return queue.get(inv_id)

    @app.post("/invoices/{inv_id}/approve")
    def approve(inv_id: int, x_reviewer: str = Header(...)):
        queue.get(inv_id) or _404()
        try:
            return try_post(inv_id, x_reviewer)
        except SapError as e:
            raise HTTPException(502, {"message": "SAP rejected the posting", "code": e.code, "detail": e.message})

    @app.post("/invoices/{inv_id}/reject")
    def reject(inv_id: int, body: Decision, x_reviewer: str = Header(...)):
        queue.get(inv_id) or _404()
        queue.update(inv_id, status="rejected", reviewer=x_reviewer, note=body.reason)
        return queue.get(inv_id)

    return app


def _404():
    raise HTTPException(404, "invoice not found")


app = create_app()
