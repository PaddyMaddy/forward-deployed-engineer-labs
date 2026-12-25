import hashlib
from pathlib import Path

from lab import mock_coreclaims
from lab.wire import build

INBOX = Path(__file__).resolve().parent.parent / "data" / "inbox"
EXPECTED = {"c01_clean.txt": ("straight_through", []), "c02_no_assignment.txt": ("deficiency", ["missing_documents"]),
            "c03_high_value.txt": ("review", ["amount_threshold"]), "c04_ocr_noise.txt": ("review", ["low_confidence"]),
            "c05_duplicate_fax.txt": ("review", ["duplicate_suspected"]), "c06_group_policy.txt": ("review", ["rule_failed"]),
            "c07_gross_amount.txt": ("review", ["rule_failed"]), "c08_clean_austin.txt": ("straight_through", []),
            "c09_watchlist_hospital.txt": ("review", ["watchlist_hospital"])}


def submit(api, idp, name, text=None):
    h = {"Authorization": "Bearer " + idp.token(["claims.submit"]), "Idempotency-Key": hashlib.sha256(name.encode()).hexdigest()[:32]}
    return api.post("/claims", json={"source_reference": name, "text": text or (INBOX / name).read_text(encoding="utf-8")}, headers=h)


def test_inbox_routes():
    api, idp, pipeline, telemetry = build()
    got = {f.name: (r := submit(api, idp, f.name).json())["route"] for f in sorted(INBOX.glob("*.txt"))}
    assert got == {k: v[0] for k, v in EXPECTED.items()}
    snap = telemetry.snapshot()
    assert snap["claims_routed"] == 9 and snap["straight_through_rate"] == 0.222


def test_reasons():
    api, idp, *_ = build()
    for f in sorted(INBOX.glob("*.txt")):
        assert submit(api, idp, f.name).json()["reasons"] == EXPECTED[f.name][1], f.name


def test_idempotent_submit_and_registration():
    api, idp, pipeline, _ = build()
    first = submit(api, idp, "c01_clean.txt").json()
    again = submit(api, idp, "c01_clean.txt").json()
    assert again["claim_id"] == first["claim_id"] and again["replayed"] is True
    assert len(mock_coreclaims.STATE["refs"]) == 1


def test_transient_coreclaims_outage_is_retried_without_duplicates():
    api, idp, pipeline, _ = build()
    mock_coreclaims.STATE["fail_next"] = 2
    body = submit(api, idp, "c01_clean.txt").json()
    assert body["status"] == "registered" and mock_coreclaims.STATE["calls"] == 3


def test_long_outage_sends_the_claim_to_review():
    api, idp, pipeline, telemetry = build()
    mock_coreclaims.STATE["fail_next"] = 5
    body = submit(api, idp, "c01_clean.txt").json()
    assert (body["route"], body["reasons"]) == ("review", ["registration_failed"]) and telemetry.counters["coreclaims.failed"] == 1


def test_kill_switch_sends_everything_to_people():
    api, idp, pipeline, _ = build(mode="manual")
    body = submit(api, idp, "c01_clean.txt").json()
    assert body["reasons"] == ["manual_mode"] and mock_coreclaims.STATE["calls"] == 0
