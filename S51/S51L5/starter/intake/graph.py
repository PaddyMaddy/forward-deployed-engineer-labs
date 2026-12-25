"""AI claims intake as a LangGraph graph: extract -> perceive (photos, voice) -> policy -> red flags -> route."""
from __future__ import annotations

import json
import operator
from pathlib import Path
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph

from .extract import extract
from .models import ClaimFacts, IntakeResult
from .perception import LabelsFileVision, TranscriptFileSpeech
from .policy_rag import PolicyRAG, load_clauses

ROOT = Path(__file__).resolve().parents[1]
FAST_TRACK_LIMIT = 5_000
DEDUCTIBLE = 250


class S(TypedDict, total=False):
    pack: str
    claim: ClaimFacts
    policy: dict
    damage: list
    transcript: str
    findings: list
    red_flags: Annotated[list[str], operator.add]
    route: str
    reasons: list[str]


def build(vision=None, speech=None, policies: dict | None = None, rag: PolicyRAG | None = None):
    vision, speech = vision or LabelsFileVision(), speech or TranscriptFileSpeech()
    policies = policies or json.loads((ROOT / "data" / "policies" / "policies.json").read_text(encoding="utf-8"))
    rag = rag or PolicyRAG(load_clauses(ROOT / "data" / "policies" / "auto-policy.md"))

    def n_extract(s: S) -> dict:
        claim = extract((Path(s["pack"]) / "claim_form.txt").read_text(encoding="utf-8"))
        pol = policies.get(claim.policy_no)
        flags = [] if pol else [f"policy {claim.policy_no} not found"]
        if pol and pol["vehicle"] != claim.vehicle:
            flags.append(f"vehicle {claim.vehicle} is not on policy {claim.policy_no}")
        return {"claim": claim, "policy": pol or {}, "red_flags": flags}

    def n_perceive(s: S) -> dict:
        pack = Path(s["pack"])
        damage = [vision.assess(p, s["claim"].description) for p in sorted((pack / "photos").glob("*.labels.json"))]
        transcript = speech.transcribe(pack / "voice_note.m4a")
        flags = []
        if not damage:
            flags.append("no photos (AUTO-5.1 asks for photos)")
        flags += [f"photo does not match the description: {d['parts']}" for d in damage if not d["consistent_with_description"]]
        return {"damage": damage, "transcript": transcript, "red_flags": flags}

    def n_policy(s: S) -> dict:
        c, pol = s["claim"], s["policy"]
        f = rag.findings(c.description, s["transcript"], c.driver, pol.get("addons", []))
        return {"findings": f}

    def n_red_flags(s: S) -> dict:
        from datetime import date
        c, pol, flags = s["claim"], s["policy"], []
        if pol:
            days = (c.loss_date - date.fromisoformat(pol["start"])).days
            if 0 <= days <= 30:
                flags.append(f"loss {days} days after the policy started")
            if not (pol["start"] <= c.loss_date.isoformat() <= pol["end"]):
                flags.append("loss date outside the policy period")
        if "(policyholder)" not in c.driver.lower():
            flags.append(f"driver is not the policyholder ({c.driver})")
        return {"red_flags": flags}

    def n_route(s: S) -> dict:
        c, f, flags = s["claim"], s["findings"], s.get("red_flags", [])
        excluded = [x for x in f if x.effect == "excluded"]
        if excluded or len(flags) >= 2:
            return {"route": "siu", "reasons": [f"{x.clause} {x.title}: {x.evidence}" for x in excluded] + flags}
        if c.estimate_usd <= FAST_TRACK_LIMIT and not flags:
            return {"route": "fast_track", "reasons": [f"estimate ${c.estimate_usd:,} within ${FAST_TRACK_LIMIT:,}, no red flags, covered under AUTO-2.1"]}
        return {"route": "adjuster", "reasons": flags or [f"estimate ${c.estimate_usd:,} above the fast-track limit"]}

    g = StateGraph(S)
    for name, fn in [("extract", n_extract), ("perceive", n_perceive), ("policy", n_policy), ("red_flags", n_red_flags), ("route", n_route)]:
        g.add_node(name, fn)
    g.add_edge(START, "extract")
    g.add_edge("extract", "perceive")
    g.add_edge("perceive", "policy")
    g.add_edge("policy", "red_flags")
    g.add_edge("red_flags", "route")
    g.add_edge("route", END)
    return g.compile()


def run(pack: str | Path, graph=None) -> IntakeResult:
    s = (graph or build()).invoke({"pack": str(pack), "red_flags": []})
    c = s["claim"]
    payable = max(0, c.estimate_usd - DEDUCTIBLE) if s["route"] != "siu" else 0
    return IntakeResult(claim=c, tenant=s["policy"].get("tenant", "unknown"), damage=s["damage"], transcript=s["transcript"],
                        findings=s["findings"], red_flags=s.get("red_flags", []), payable_estimate_usd=payable,
                        route=s["route"], reasons=s["reasons"])
