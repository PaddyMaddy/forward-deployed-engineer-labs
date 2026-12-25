import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "final" / "rules"))
import engine  # noqa: E402

CASES = json.loads((HERE / "final" / "rules" / "rule_cases.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", CASES, ids=[c["name"] for c in CASES])
def test_routing(case):
    ctx = dict(case["context"], existing_claims=[tuple(x) for x in case["context"]["existing_claims"]])
    out = engine.evaluate(case["claim"], ctx)
    assert out["route"] == case["expected_route"]
    assert out["reasons"] == case["expected_reasons"]
    assert all(r["rules_version"] == "1.0.0" for r in out["results"]) and len(out["results"]) == 14


def test_npi_check_digit_on_the_cms_example():
    assert engine.npi_check_digit("123456789") == "3"            # CMS NPI check-digit example: 1234567893
    assert engine.npi_valid("1234567893") and not engine.npi_valid("1234567890")
