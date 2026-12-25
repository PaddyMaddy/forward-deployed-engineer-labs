from fastapi.testclient import TestClient

from backend import runs
from backend.runs import NewRun, advance, plan

c = TestClient(runs.app)


def states(run):
    return [s.status for s in run.steps]


def test_happy_path_with_one_automatic_retry_and_an_approval():
    r = plan(NewRun(note_failures=1))
    t = 0.0
    advance(r, t)
    assert states(r) == ["running", "queued", "queued", "queued"]
    advance(r, t := t + 1.0)                     # lookup done, search starts
    advance(r, t := t + 1.5)                     # search done, s3 needs approval
    assert states(r)[:3] == ["succeeded", "succeeded", "awaiting_approval"] and r.status == "awaiting_approval"
    r.steps[2].approval = runs.Approval(decision="approved", by="Paddy", at=t)
    r.steps[2].status = "queued"
    advance(r, t)
    advance(r, t := t + 2.0)                     # reset done, note attempt 1 starts
    advance(r, t := t + 1.0)                     # note attempt 1 fails -> waiting_retry, due in 2 s
    s4 = r.steps[3]
    assert s4.status == "waiting_retry" and s4.attempts == 1 and "503" in s4.error and s4.next_retry_at == t + 2.0
    advance(r, t := t + 2.0)                     # attempt 2 starts
    advance(r, t := t + 1.0)                     # and succeeds
    assert r.status == "completed" and s4.attempts == 2 and s4.output == {"number": "INC0010002", "work_note_added": True}


def test_failure_after_three_attempts_then_manual_retry_over_http():
    r = c.post("/api/runs", json={"note_failures": 3}).json()
    run = runs.RUNS[r["id"]]
    for s in run.steps[:3]:                      # fast-forward the first three steps
        s.status, s.approval = "succeeded", None
    t = 0.0
    for _ in range(12):
        advance(run, t := t + 5.0)
    assert run.status == "failed" and run.steps[3].attempts == 3
    assert c.post(f"/api/runs/{run.id}/steps/s3/retry").status_code == 409
    after = c.post(f"/api/runs/{run.id}/steps/s4/retry").json()
    assert after["steps"][3]["status"] == "running" and after["steps"][3]["attempts"] == 1


def test_reject_needs_a_reason_and_skips_later_steps():
    r = plan(NewRun())
    runs.RUNS[r.id] = r
    for s in r.steps[:2]:
        s.status = "succeeded"
    r.steps[2].status = "awaiting_approval"
    assert c.post(f"/api/runs/{r.id}/steps/s3/reject", json={"by": "Maddy"}).status_code == 422
    body = c.post(f"/api/runs/{r.id}/steps/s3/reject", json={"by": "Maddy", "reason": "User is presenting to a customer"}).json()
    assert body["status"] == "stopped" and [s["status"] for s in body["steps"]][2:] == ["rejected", "skipped"]
    assert body["steps"][2]["approval"]["by"] == "Maddy"
    assert c.get(f"/api/runs/{r.id}").json()["status"] == "stopped"          # stays stopped on the next poll


def test_unknown_run_is_404():
    assert c.get("/api/runs/run_nope").status_code == 404
