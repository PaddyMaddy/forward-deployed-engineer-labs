import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from intake.graph import run  # noqa: E402
from intake.policy_rag import PolicyRAG, load_clauses  # noqa: E402

C = ROOT / "data" / "claims"


def test_simple_claim_is_fast_tracked_with_citations():
    r = run(C / "CP-001")
    assert r.route == "fast_track" and r.payable_estimate_usd == 1550 and r.tenant == "pm-retail"
    assert [f.clause for f in r.findings] == ["AUTO-2.1", "AUTO-2.3", "AUTO-3.2"]


def test_large_claim_goes_to_an_adjuster():
    r = run(C / "CP-002")
    assert r.route == "adjuster" and "above the fast-track limit" in r.reasons[0]


def test_exclusion_and_red_flags_go_to_siu():
    r = run(C / "CP-003")
    assert r.route == "siu" and r.payable_estimate_usd == 0
    assert any(f.clause == "AUTO-4.1" and f.effect == "excluded" for f in r.findings)
    assert "loss 5 days after the policy started" in r.red_flags


def test_policy_rag_retrieves_relevant_clause():
    rag = PolicyRAG(load_clauses(ROOT / "data" / "policies" / "auto-policy.md"))
    assert rag.search("driver had alcohol")[0] == "AUTO-4.1" and rag.search("deductible physical damage")[0] in ("AUTO-2.3", "AUTO-2.1")
