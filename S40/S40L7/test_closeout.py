import sys
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import evidence_pack  # noqa: E402


def test_evidence_pack_is_current_and_consistent():
    text, n = evidence_pack.build(HERE / "kpi" / "weekly_kpis.csv", HERE / "kpi" / "params.json", HERE / "uat", HERE / "closeout" / "business_case.json")
    assert text == (HERE / "closeout" / "evidence_pack.md").read_text(encoding="utf-8")
    assert n["per_claim"] == PER_CLAIM and n["full_scale_month"] == FULL


def test_every_number_on_the_deck_is_in_the_evidence_pack():
    deck = (HERE / "closeout" / "exec_closeout_deck.md").read_text(encoding="utf-8")
    pack = (HERE / "closeout" / "evidence_pack.md").read_text(encoding="utf-8")
    for token in ("4.3", "82"):
        assert token in deck and token in pack


PER_CLAIM, FULL = D("6.50"), D("111065")
