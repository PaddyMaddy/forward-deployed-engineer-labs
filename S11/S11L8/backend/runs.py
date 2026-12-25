"""Agent-run backend (simulated tools) for the tool-execution, approval and retry UI.

A run is a list of tool steps. GET /api/runs/{id} advances the run to "now" before answering, so the state machine is
deterministic and needs no background worker:

  queued -> running -> succeeded
                    -> waiting_retry (backoff 2 s, 4 s) -> running ...      (transient tool failure)
                    -> failed (attempts used up; POST .../retry starts again)
  queued -> awaiting_approval -> (approve) queued -> running ...   |   (reject) rejected, later steps skipped

Run: uvicorn backend.runs:app --port 8000
"""
from __future__ import annotations

import time
import uuid
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

StepStatus = Literal["queued", "running", "waiting_retry", "succeeded", "failed", "awaiting_approval", "rejected", "skipped"]
RunStatus = Literal["running", "awaiting_approval", "failed", "completed", "stopped"]
DURATION = {"lookup_incident": 1.0, "search_kb": 1.5, "reset_vpn_profile": 2.0, "post_work_note": 1.0}


class Approval(BaseModel):
    decision: Literal["approved", "rejected"]
    by: str
    reason: str = ""
    at: float


class Step(BaseModel):
    id: str
    tool: str
    title: str
    args: dict
    risk: Literal["read", "write"]
    needs_approval: bool = False
    status: StepStatus = "queued"
    attempts: int = 0
    max_attempts: int = 3
    started_at: float | None = None
    ended_at: float | None = None
    next_retry_at: float | None = None
    output: dict | list | None = None
    error: str | None = None
    approval: Approval | None = None


class Run(BaseModel):
    id: str
    goal: str
    status: RunStatus = "running"
    steps: list[Step]
    failures_left: int = 1                         # practice switch: how often post_work_note fails before it works


class NewRun(BaseModel):
    number: str = Field(default="INC0010002", pattern=r"^INC\d{7}$")
    user: str = "paddy@paddymaddy.com"
    note_failures: int = Field(default=1, ge=0, le=5)


class Decision(BaseModel):
    by: str = Field(min_length=1)
    reason: str = ""


RUNS: dict[str, Run] = {}
app = FastAPI(title="PaddyMaddy agent runs (simulated tools)", version="1.0.0")


def plan(body: NewRun) -> Run:
    s = [Step(id="s1", tool="lookup_incident", title="Look up the incident", args={"number": body.number}, risk="read"),
         Step(id="s2", tool="search_kb", title="Search the knowledge base", args={"query": "VPN drops every few minutes"}, risk="read"),
         Step(id="s3", tool="reset_vpn_profile", title="Reset the user's VPN profile", args={"user": body.user}, risk="write", needs_approval=True),
         Step(id="s4", tool="post_work_note", title="Post a work note to the incident", args={"number": body.number, "note": "VPN profile reset; user asked to sign in again."}, risk="write")]
    return Run(id=f"run_{uuid.uuid4().hex[:8]}", goal=f"Fix VPN drops for {body.number}", steps=s, failures_left=body.note_failures)


def execute(run: Run, step: Step) -> dict | list:
    """The simulated tools. Raises RuntimeError for a transient failure."""
    if step.tool == "lookup_incident":
        return {"number": step.args["number"], "short_description": "VPN drops every 10 minutes (sample)", "caller": "paddy@paddymaddy.com", "priority": 2}
    if step.tool == "search_kb":
        return [{"id": "KB0010001", "title": "Fix VPN drops on the PaddyMaddy client", "score": 0.91}]
    if step.tool == "reset_vpn_profile":
        return {"user": step.args["user"], "profile": "paddymaddy-vpn-v7", "sessions_ended": 2}
    if step.tool == "post_work_note":
        if run.failures_left > 0:
            run.failures_left -= 1
            raise RuntimeError("ServiceNow answered 503 Service Unavailable")
        return {"number": step.args["number"], "work_note_added": True}
    raise ValueError(step.tool)


def advance(run: Run, now: float) -> Run:
    if run.status == "stopped":                    # a reviewer rejected a step: nothing more runs
        return run
    for _ in range(20):                            # several transitions can be due at once
        step = next((s for s in run.steps if s.status not in ("succeeded", "rejected", "skipped")), None)
        if step is None:
            run.status = "completed"
            return run
        if step.status == "failed":
            run.status = "failed"
            return run
        if step.status == "awaiting_approval":
            run.status = "awaiting_approval"
            return run
        run.status = "running"
        if step.status == "queued":
            if step.needs_approval and step.approval is None:
                step.status = "awaiting_approval"
                continue
            step.status, step.started_at, step.attempts = "running", now, step.attempts + 1
            return run
        if step.status == "waiting_retry":
            if now < (step.next_retry_at or 0):
                return run
            step.status, step.started_at, step.attempts, step.error = "running", now, step.attempts + 1, None
            return run
        if step.status == "running":
            if step.started_at is not None and now < step.started_at + DURATION[step.tool]:
                return run
            try:
                step.output = execute(run, step)
                step.status, step.ended_at, step.next_retry_at = "succeeded", now, None
            except RuntimeError as e:
                step.error, step.ended_at = str(e), now
                if step.attempts >= step.max_attempts:
                    step.status = "failed"
                else:
                    step.status, step.next_retry_at = "waiting_retry", now + 2.0 * 2 ** (step.attempts - 1)
    return run


def get_run(run_id: str) -> Run:
    if run_id not in RUNS:
        raise HTTPException(404, "run not found")
    return RUNS[run_id]


def get_step(run: Run, step_id: str) -> Step:
    step = next((s for s in run.steps if s.id == step_id), None)
    if step is None:
        raise HTTPException(404, "step not found")
    return step


@app.post("/api/runs", status_code=201)
def create_run(body: NewRun) -> Run:
    run = plan(body)
    RUNS[run.id] = advance(run, time.time())
    return run


@app.get("/api/runs/{run_id}")
def read_run(run_id: str) -> Run:
    return advance(get_run(run_id), time.time())


@app.post("/api/runs/{run_id}/steps/{step_id}/approve")
def approve(run_id: str, step_id: str, d: Decision) -> Run:
    run = get_run(run_id)
    step = get_step(run, step_id)
    if step.status != "awaiting_approval":
        raise HTTPException(409, f"step is {step.status}, not awaiting approval")
    step.approval, step.status = Approval(decision="approved", by=d.by, reason=d.reason, at=time.time()), "queued"
    return advance(run, time.time())


@app.post("/api/runs/{run_id}/steps/{step_id}/reject")
def reject(run_id: str, step_id: str, d: Decision) -> Run:
    run = get_run(run_id)
    step = get_step(run, step_id)
    if step.status != "awaiting_approval":
        raise HTTPException(409, f"step is {step.status}, not awaiting approval")
    if not d.reason.strip():
        raise HTTPException(422, "a reason is required to reject")
    step.approval, step.status = Approval(decision="rejected", by=d.by, reason=d.reason, at=time.time()), "rejected"
    for later in run.steps[run.steps.index(step) + 1:]:
        later.status = "skipped"
    run.status = "stopped"
    return run


@app.post("/api/runs/{run_id}/steps/{step_id}/retry")
def retry(run_id: str, step_id: str) -> Run:
    run = get_run(run_id)
    step = get_step(run, step_id)
    if step.status != "failed":
        raise HTTPException(409, f"step is {step.status}, only failed steps can be retried")
    step.status, step.attempts, step.error, step.next_retry_at = "queued", 0, None, None
    return advance(run, time.time())
