import json
from pathlib import Path

from tools.assess_eshop import assess, markdown

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures" / "legacy-mvc"


def test_assessment_on_a_small_legacy_project():
    a = assess(FIX, ROOT / "data" / "advisories-2026-11-30.json")
    assert a["framework"] == "v4.7.2" and not a["sdk_style"]
    assert a["patterns"]["System.Web"] == 2 and a["patterns"]["HttpContext.Current"] == 1
    assert a["patterns"]["Server.MapPath"] == 1
    md = markdown(a)
    assert "| Newtonsoft.Json | 12.0.1 | System.Text.Json (or Newtonsoft.Json 13.0.1+) | GHSA-5crp-9r3c-p9vr high (fixed in 13.0.1) |" in md


def test_saved_advisories_are_real_records():
    adv = json.loads((ROOT / "data" / "advisories-2026-11-30.json").read_text())
    assert {x["cve"] for v in adv.values() for x in v} == {"CVE-2024-21907", "CVE-2026-40021"}
