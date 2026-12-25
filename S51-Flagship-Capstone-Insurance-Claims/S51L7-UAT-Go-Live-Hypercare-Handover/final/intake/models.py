from __future__ import annotations

from datetime import date

from pydantic import BaseModel


class ClaimFacts(BaseModel):
    policy_no: str
    vehicle: str
    loss_date: date
    place: str
    description: str
    estimate_usd: int
    driver: str


class Finding(BaseModel):
    clause: str          # e.g. AUTO-4.1
    title: str
    effect: str          # covered | deductible | excluded | late
    evidence: str


class IntakeResult(BaseModel):
    claim: ClaimFacts
    tenant: str
    damage: list[dict]
    transcript: str
    findings: list[Finding]
    red_flags: list[str]
    payable_estimate_usd: int
    route: str           # fast_track | adjuster | siu
    reasons: list[str]
