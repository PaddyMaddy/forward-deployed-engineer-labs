"""Mock PolicyAdmin REST API (GET /policies/{policyNo}) serving data/policyadmin_policies.json (sample data)."""
import json
from pathlib import Path

from fastapi import FastAPI, HTTPException

POLICIES = {p["policy_no"]: p for p in json.loads((Path(__file__).resolve().parent.parent / "data" / "policyadmin_policies.json").read_text(encoding="utf-8"))}
app = FastAPI(title="PolicyAdmin (mock)")


@app.get("/policies/{policy_no}")
def get_policy(policy_no: str):
    if policy_no not in POLICIES:
        raise HTTPException(404, "policy not found")
    return POLICIES[policy_no]
