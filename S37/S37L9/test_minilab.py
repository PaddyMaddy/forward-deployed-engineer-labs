import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import ai_spec_check  # noqa: E402
import brd_lint  # noqa: E402
import trace_check  # noqa: E402

F = HERE / "final"


def test_reference_documents_pass_all_checks():
    assert brd_lint.lint(F / "BRD_PriorAuth_v1.0.md") == ([], {"FR": 9, "DR": 3, "IR": 3, "AC": 9})
    assert trace_check.check(F / "BRD_PriorAuth_v1.0.md", F / "TDD_PriorAuth_v1.0.md", F / "trace_matrix.csv") == ([], 9)
    assert ai_spec_check.check(F / "AI_Spec_PriorAuth_v1.0.md") == []


def test_starter_templates_list_the_work():
    assert "FR-01: no 'shall' (not a testable requirement)" in brd_lint.lint(HERE / "starter" / "BRD_template.md")[0]
    gaps = ai_spec_check.check(HERE / "starter" / "AI_Spec_template.md")
    assert "model table has 0 candidate(s) (need at least 2)" in gaps and "evaluation strategy has 0 numeric threshold(s) (need at least 3)" in gaps
