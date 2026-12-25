import hashlib
from pathlib import Path

from lab.wire import build

INBOX = Path(__file__).resolve().parent.parent / "data" / "inbox"


def submit(api, idp, name):
    h = {"Authorization": "Bearer " + idp.token(["claims.submit"]), "Idempotency-Key": hashlib.sha256(name.encode()).hexdigest()[:32]}
    return api.post("/claims", json={"source_reference": name, "text": (INBOX / name).read_text(encoding="utf-8")}, headers=h).json()


def test_watchlist_hospital_goes_to_review():
    api, idp, *_ = build()
    body = submit(api, idp, "c09_watchlist_hospital.txt")
    assert (body["route"], body["reasons"]) == ("review", ["watchlist_hospital"])


def test_name_match_when_the_npi_on_the_bill_is_wrong():
    api, idp, pipeline, _ = build()
    text = (INBOX / "c09_watchlist_hospital.txt").read_text(encoding="utf-8")
    import re
    text = re.sub(r"NPI: \d+", "NPI: 1234567893", text)
    h = {"Authorization": "Bearer " + idp.token(["claims.submit"]), "Idempotency-Key": "x" * 32}
    body = api.post("/claims", json={"source_reference": "c09b", "text": text}, headers=h).json()
    assert "watchlist_hospital" in body["reasons"]


def test_rules_version_is_bumped():
    api, idp, pipeline, _ = build()
    submit(api, idp, "c01_clean.txt")
    versions = {r[0] for r in pipeline.store.db.execute("SELECT DISTINCT rules_version FROM validations")}
    assert versions == {"1.1.0"}
