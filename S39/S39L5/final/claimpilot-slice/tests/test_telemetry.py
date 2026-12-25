import hashlib
import json
from pathlib import Path

from app.telemetry import redact
from lab.wire import build

INBOX = Path(__file__).resolve().parent.parent / "data" / "inbox"


def test_logs_carry_no_personal_data_and_have_correlation_ids():
    api, idp, pipeline, telemetry = build()
    h = {"Authorization": "Bearer " + idp.token(["claims.submit"])}
    for f in sorted(INBOX.glob("*.txt")):
        api.post("/claims", json={"source_reference": f.name, "text": f.read_text(encoding="utf-8")}, headers=dict(h, **{"Idempotency-Key": hashlib.sha256(f.name.encode()).hexdigest()[:32]}))
    text = "\n".join(telemetry.lines)
    assert "84-5550123" not in text and "Linda" not in text and "@" not in text
    assert all(json.loads(line)["claim_id"] for line in telemetry.lines)
    snap = telemetry.snapshot()
    assert (snap["claims_routed"], snap["straight_through_rate"], snap["review_rate"], snap["deficiency_rate"]) == (9, 0.222, 0.667, 0.111)


def test_redaction():
    # Placeholder values are assembled from parts, so no real-looking number is stored in this file.
    ssn = "-".join(["000", "00", "0000"])      # shaped like a social security number, not a real one
    phone = "(" + "000" + ") " + "000" + "-" + "0000"  # shaped like a US phone number, not a real one
    assert redact(f"SSN {ssn}, EIN 84-5550123, phone {phone}, NPI 1234567893 of Linda Harris (sample), mail dana.kim@cascade-mutual.example.com") == \
        "SSN [ssn], EIN [tax-id], phone [phone], NPI [number] of [name], mail [email]"
