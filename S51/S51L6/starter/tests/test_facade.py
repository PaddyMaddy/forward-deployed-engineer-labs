import asyncio
import json
import sys
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from facade.app import bucket, create_app, parse_legacy  # noqa: E402
from legacy.clm1998 import app as legacy_app  # noqa: E402
from new_service.claims_status import create_app as new_app  # noqa: E402


def client(tmp_path, mode, percent=0, new=None):
    flags = tmp_path / "flags.json"
    flags.write_text(json.dumps({"claim_status": {"mode": mode, "new_percent": percent}}))
    legacy = httpx.AsyncClient(transport=httpx.ASGITransport(app=legacy_app), base_url="http://l")
    new = new or httpx.AsyncClient(transport=httpx.ASGITransport(app=new_app()), base_url="http://n")
    app = create_app(legacy, new, flags, tmp_path / "parity.jsonl")
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://f"), tmp_path / "parity.jsonl"


def get(c, no):
    return asyncio.run(c.get(f"/claims/{no}/status"))


def test_legacy_adapter_parses_fixed_width():
    line = f"{'MC-2026-000102':<14}{'03':>2}{'20261105':>8}{'ADJUSTER REVIEW':<20}{4500:09d}"
    assert parse_legacy(line) == {"claim_no": "MC-2026-000102", "status": "under_review", "updated": "2026-11-05", "stage": "Adjuster Review", "reserve_usd": 4500}


def test_shadow_answers_from_legacy_and_logs_differences(tmp_path):
    # a new service with the first (wrong) mapping: 07 -> settled
    wrong = httpx.AsyncClient(transport=httpx.MockTransport(lambda req: httpx.Response(200, json={
        "claim_no": "MC-2026-000105", "status": "settled", "updated": "2026-11-13", "stage": "Closed No Payment", "reserve_usd": 0})), base_url="http://n")
    c, log = client(tmp_path, "shadow", new=wrong)
    r = get(c, "MC-2026-000105")
    assert r.headers["X-Served-By"] == "legacy" and r.json()["status"] == "closed_without_payment"
    rec = json.loads(log.read_text().splitlines()[-1])
    assert rec["match"] is False and rec["diff"] == {"status": ["closed_without_payment", "settled"]}


def test_shadow_full_parity_after_the_mapping_fix(tmp_path):
    c, log = client(tmp_path, "shadow")
    for n in range(1, 9):
        get(c, f"MC-2026-0001{n:02d}")
    assert all(json.loads(x)["match"] for x in log.read_text().splitlines())


def test_canary_is_stable_per_claim(tmp_path):
    c, _ = client(tmp_path, "canary", 50)
    for no in ("MC-2026-000101", "MC-2026-000104"):
        want = "new" if bucket(no) < 50 else "legacy"
        assert {get(c, no).headers["X-Served-By"] for _ in range(3)} == {want}


def test_new_mode_falls_back_to_legacy_when_new_is_down(tmp_path):
    broken = httpx.AsyncClient(transport=httpx.MockTransport(lambda req: httpx.Response(503)), base_url="http://n")
    c, _ = client(tmp_path, "new", new=broken)
    r = get(c, "MC-2026-000103")
    assert r.status_code == 200 and r.headers["X-Served-By"] == "legacy-fallback"


def test_unknown_claim_is_404_everywhere(tmp_path):
    for mode in ("legacy", "new"):
        c, _ = client(tmp_path, mode)
        assert get(c, "MC-2026-999999").status_code == 404
