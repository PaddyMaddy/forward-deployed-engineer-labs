import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import trace_check  # noqa: E402

ARGS = [HERE / "input" / "BRD_ClaimPilot_v1.0.md", HERE / "final" / "TDD_ClaimPilot_v1.0.md", HERE / "final" / "trace_matrix.csv", HERE / "final" / "rules" / "rule_cases.json"]


def test_every_fr_is_traced():
    assert trace_check.check(*ARGS) == ([], 16)


def test_a_missing_row_and_a_wrong_section_are_reported(tmp_path):
    rows = (HERE / "final" / "trace_matrix.csv").read_text(encoding="utf-8").splitlines()
    rows = [r for r in rows if not r.startswith("FR-16")]
    rows = [r.replace("FR-13,1. Architecture", "FR-13,9. Dashboards") for r in rows]
    (tmp_path / "t.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    problems, _ = trace_check.check(ARGS[0], ARGS[1], tmp_path / "t.csv", ARGS[3])
    assert "FR-16: not in the trace matrix" in problems and "FR-13: TDD section '9. Dashboards' does not exist" in problems
