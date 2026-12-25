"""The slice: extract -> PolicyAdmin -> rules -> route -> register / review / deficiency, with audit and telemetry."""
from __future__ import annotations

import csv
import time
import uuid
from pathlib import Path

from app.coreclaims import CoreClaimsClient, CoreClaimsError
from app.extract import RuleExtractor
from app.policy_client import PolicyClient
from app.store import Store
from app.telemetry import Telemetry
from rules import engine

WATCHLIST = Path(__file__).resolve().parent.parent / "data" / "hospital_watchlist.csv"


def load_watchlist(path=WATCHLIST):
    """Compliance watch list (CR-004): NPIs and hospital names, refreshed weekly by compliance."""
    if not Path(path).exists():
        return {"npis": set(), "names": set()}
    rows = list(csv.DictReader(open(path, encoding="utf-8", newline="")))
    return {"npis": {r["npi"].strip() for r in rows}, "names": {r["hospital"].strip().upper() for r in rows}}


class Pipeline:
    def __init__(self, store: Store, policy: PolicyClient, coreclaims: CoreClaimsClient, telemetry: Telemetry,
                 extractor=None, mode: str = "auto", received_on: str = "2027-02-23"):
        self.store, self.policy, self.cc, self.t = store, policy, coreclaims, telemetry
        self.extractor = extractor or RuleExtractor()
        self.mode, self.received_on = mode, received_on
        self.watchlist = load_watchlist()

    def existing(self, cid):
        rows = self.store.db.execute("""SELECT m.value AS m, a.value AS a, b.value AS b FROM extracted_fields m
            JOIN extracted_fields a ON a.claim_id = m.claim_id AND a.field_name = 'admission_date'
            JOIN extracted_fields b ON b.claim_id = m.claim_id AND b.field_name = 'patient_control_no'
            JOIN claims c ON c.id = m.claim_id
            WHERE m.field_name = 'member_id' AND m.claim_id != ? AND c.status IN ('registered', 'registering', 'needs_review')""", (cid,)).fetchall()
        return [(r["m"], r["a"], r["b"]) for r in rows]

    def process(self, cid: str, text: str) -> dict:
        start = time.perf_counter()
        if self.mode == "manual":
            self.store.set_status(cid, "needs_review", "pipeline")
            self.store.db.execute("INSERT INTO review_tasks VALUES (?,?,?,?,?)", (str(uuid.uuid4()), cid, "manual_mode", "open", None))
            self.t.event("claim.routed", cid, route="review", reasons=["manual_mode"])
            return {"claim_id": cid, "route": "review", "reasons": ["manual_mode"]}
        self.store.set_status(cid, "extracting", "pipeline")
        ex = self.extractor.extract(text)
        for k, v in ex.fields.items():
            self.store.db.execute("INSERT OR REPLACE INTO extracted_fields VALUES (?,?,?,?,?)", (cid, k, v["value"], v["confidence"], ex.extractor))
        self.t.event("claim.extracted", cid, extractor=ex.extractor, documents=len(ex.documents),
                     low_confidence=sum(1 for v in ex.fields.values() if v["confidence"] < 0.9))
        pol = self.policy.get(ex.fields["policy_no"]["value"]) if ex.fields["policy_no"]["value"] else None
        ctx = {"policy": pol or {}, "existing_claims": self.existing(cid), "received_on": self.received_on, "watchlist": self.watchlist}
        out = engine.evaluate({"fields": ex.fields, "documents": ex.documents}, ctx)
        for r in out["results"]:
            self.store.db.execute("INSERT INTO validations VALUES (?,?,?,?)", (cid, r["rule_id"], r["result"], r["rules_version"]))
        route, reasons = out["route"], out["reasons"]
        if route == "straight_through":
            self.store.set_status(cid, "registering", "pipeline")
            try:
                no, existing = self.cc.register(cid, ex.fields)
                self.store.set_status(cid, "registered", "adapters", coreclaims_claim_no=no)
                self.t.event("coreclaims.registered", cid, existing=existing)
            except CoreClaimsError as e:
                self.t.event("coreclaims.failed", cid, error=str(e))
                route, reasons = "review", ["registration_failed"]
        if route == "review":
            self.store.set_status(cid, "needs_review", "pipeline")
            self.store.db.execute("INSERT INTO review_tasks VALUES (?,?,?,?,?)", (str(uuid.uuid4()), cid, reasons[0], "open", None))
        if route == "deficiency":
            self.store.set_status(cid, "deficient", "pipeline")
        failed = [r["rule_id"] for r in out["results"] if r["result"] != "pass"]
        self.t.event("claim.routed", cid, route=route, reasons=reasons, failed_rules=failed, duration_ms=round((time.perf_counter() - start) * 1000, 1))
        return {"claim_id": cid, "route": route, "reasons": reasons, "failed_rules": failed}
