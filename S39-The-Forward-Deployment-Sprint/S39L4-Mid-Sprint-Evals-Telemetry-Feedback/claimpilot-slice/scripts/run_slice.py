"""Run the thin slice end to end on the sample inbox: submit as the ingestor, then act as a reviewer.
Usage (from claimpilot-slice/):  python scripts/run_slice.py
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from lab.wire import build  # noqa: E402


def main():
    api, idp, pipeline, telemetry = build()
    ingest = {"Authorization": "Bearer " + idp.token(["claims.submit"], user="ingestor@cascade-mutual.example.com")}
    print(f"{'file':<28} {'route':<17} {'status':<13} {'CoreClaims no':<14} reasons / failed rules")
    for f in sorted((ROOT / "data" / "inbox").glob("*.txt")):
        key = hashlib.sha256(f.name.encode()).hexdigest()[:32]
        r = api.post("/claims", json={"source_reference": f.name, "text": f.read_text(encoding="utf-8")}, headers=dict(ingest, **{"Idempotency-Key": key}))
        body = r.json()
        c = pipeline.store.claim(body["claim_id"])
        failed = [v["rule_id"] for v in api.get(f"/claims/{body['claim_id']}", headers={"Authorization": "Bearer " + idp.token(["ops_viewer"])}).json()["validations"] if v["result"] != "pass"]
        print(f"{f.name:<28} {body['route']:<17} {c['status']:<13} {c['coreclaims_claim_no'] or '-':<14} {', '.join(body['reasons']) or '-'} {failed or ''}")
    again = api.post("/claims", json={"source_reference": "c01", "text": "x"}, headers=dict(ingest, **{"Idempotency-Key": hashlib.sha256(b"c01_clean.txt").hexdigest()[:32]}))
    print("replay of c01 with the same Idempotency-Key ->", again.status_code, {k: again.json()[k] for k in ("status", "replayed")})
    reviewer = {"Authorization": "Bearer " + idp.token(["reviewer"])}
    tasks = api.get("/review-tasks", headers=reviewer).json()
    print(f"open review tasks: {len(tasks)} ->", sorted(t["reason"] for t in tasks))
    viewer = {"Authorization": "Bearer " + idp.token(["ops_viewer"])}
    print("ops_viewer tries to decide ->", api.post(f"/review-tasks/{tasks[0]['id']}/decision", json={"decision": "approve"}, headers=viewer).status_code)
    print("reviewer rejects without a reason ->", api.post(f"/review-tasks/{tasks[0]['id']}/decision", json={"decision": "reject"}, headers=reviewer).status_code)
    print("dashboard:", json.dumps({k: v for k, v in telemetry.snapshot().items() if k != "p95_ms"}))


if __name__ == "__main__":
    main()
