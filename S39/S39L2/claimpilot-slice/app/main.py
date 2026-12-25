"""ClaimPilot slice API (subset of the LLD contract): submit, read, review, readiness."""
from __future__ import annotations

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel

from app.auth import require_role
from app.pipeline import Pipeline


class Submission(BaseModel):
    source_reference: str
    channel: str = "email"
    text: str


class Decision(BaseModel):
    decision: str
    reason: str | None = None


def create_app(pipeline: Pipeline) -> FastAPI:
    app = FastAPI(title="ClaimPilot slice", version="0.3.0")
    store = pipeline.store

    @app.get("/health/ready")
    def ready():
        store.db.execute("SELECT 1")
        return {"status": "ready", "mode": pipeline.mode}

    @app.post("/claims", status_code=202)
    def submit(body: Submission, idempotency_key: str = Header(..., min_length=16), who: dict = Depends(require_role("claims.submit"))):
        cid, new = store.create_claim(idempotency_key, body.source_reference, body.channel, who.get("azp", "ingestor"))
        if not new:
            c = store.claim(cid)
            return {"claim_id": cid, "status": c["status"], "replayed": True}
        result = pipeline.process(cid, body.text)
        return {"claim_id": cid, "status": store.claim(cid)["status"], "route": result["route"], "reasons": result["reasons"]}

    @app.get("/claims/{claim_id}")
    def get_claim(claim_id: str, who: dict = Depends(require_role("reviewer", "ops_viewer", "team_lead"))):
        c = store.claim(claim_id)
        if not c:
            raise HTTPException(404, "no such claim")
        c["validations"] = [dict(r) for r in store.db.execute("SELECT rule_id, result FROM validations WHERE claim_id = ?", (claim_id,))]
        return c

    @app.get("/review-tasks")
    def tasks(who: dict = Depends(require_role("reviewer", "team_lead"))):
        return [dict(r) for r in store.db.execute("SELECT * FROM review_tasks WHERE status = 'open'")]

    @app.post("/review-tasks/{task_id}/decision")
    def decide(task_id: str, body: Decision, who: dict = Depends(require_role("reviewer", "team_lead"))):
        if body.decision in ("query", "reject") and not body.reason:
            raise HTTPException(400, "a reason is required for query and reject")
        row = store.db.execute("SELECT * FROM review_tasks WHERE id = ?", (task_id,)).fetchone()
        if not row:
            raise HTTPException(404, "no such task")
        store.db.execute("UPDATE review_tasks SET status = 'done', decision = ? WHERE id = ?", (body.decision, task_id))
        store.audit(row["claim_id"], who.get("preferred_username", "reviewer"), "review." + body.decision, {"reason": body.reason})
        return {"task_id": task_id, "decision": body.decision}

    return app
