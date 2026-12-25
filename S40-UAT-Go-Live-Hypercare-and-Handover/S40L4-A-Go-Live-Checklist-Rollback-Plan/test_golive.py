import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import readiness  # noqa: E402
import reconcile  # noqa: E402


def test_readiness_blocks_on_one_mandatory_item():
    r = readiness.readiness(HERE / "golive" / "go_live_checklist.csv", "2027-03-17")
    assert (r["done"], r["mandatory"], r["go"]) == (18, 19, False)
    assert [b["id"] for b in r["blocking"]] == ["GL-19"]


def test_reconciliation_finds_the_parked_claim_and_the_hand_edit():
    r = reconcile.reconcile(HERE / "data" / "claimpilot_registered_2027-03-22.csv", HERE / "data" / "coreclaims_export_2027-03-22.csv")
    assert r["missing_in_coreclaims"] == ["cp-2027-0322-0017"]
    assert [m[0] for m in r["amount_mismatch"]] == ["cp-2027-0322-0023"]
    assert r["duplicate_claim_numbers"] == [] and r["manual_in_coreclaims"] == 1
