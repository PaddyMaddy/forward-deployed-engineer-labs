"""card-ops interest service API (FastAPI).

    uvicorn service.api:app --port 9961
GET  /health
GET  /accounts/{acct_id}                      account summary
GET  /accounts/{acct_id}/interest-preview     this month's interest per category, explained (read-only, posts nothing)
"""
from __future__ import annotations

from decimal import Decimal

from fastapi import FastAPI, HTTPException

from .interest import find_rate, monthly_interest
from .repo import make_repo

app = FastAPI(title="card-ops interest service", version="1.0")


def money(d: Decimal) -> str:
    return f"{d:.2f}"


@app.get("/health")
def health():
    return {"status": "ok", "service": "interest", "version": app.version}


@app.get("/accounts/{acct_id}")
def account(acct_id: int):
    a = make_repo().account(acct_id)
    if not a:
        raise HTTPException(404, f"account {acct_id} not found")
    return {"acct_id": a["acct_id"], "active": a["active"] == "Y", "group_id": a["group_id"], "curr_bal": money(a["curr_bal"]),
            "credit_limit": money(a["credit_limit"]), "card_last4": a["card_num"][-4:]}


@app.get("/accounts/{acct_id}/interest-preview")
def interest_preview(acct_id: int):
    repo = make_repo()
    a = repo.account(acct_id)
    if not a:
        raise HTTPException(404, f"account {acct_id} not found")
    rates = {(d["group_id"], d["type_cd"], d["cat_cd"]): d["int_rate"] for d in repo.disclosure()}
    lines, total = [], Decimal("0.00")
    for b in repo.balances(acct_id):
        rate, used_default = find_rate(rates, a["group_id"], b["type_cd"], b["cat_cd"])
        amt = monthly_interest(b["bal"], rate) if rate else Decimal("0.00")
        total += amt
        lines.append({"type_cd": b["type_cd"], "cat_cd": b["cat_cd"], "balance": money(b["bal"]), "annual_rate": money(rate),
                      "rate_group": "DEFAULT" if used_default else a["group_id"], "interest": money(amt),
                      "rule": "BR-3 zero rate: no interest" if rate == 0 else "BR-1 balance x rate / 1200, truncated to cents"})
    return {"acct_id": acct_id, "lines": lines, "total_interest": money(total)}
