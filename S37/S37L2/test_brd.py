import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import brd_lint  # noqa: E402
import export_requirements  # noqa: E402

BRD = HERE / "final" / "BRD_ClaimPilot_v1.0.md"


def test_final_brd_is_clean():
    problems, counts = brd_lint.lint(BRD)
    assert problems == [] and counts == {"FR": 16, "DR": 8, "IR": 5, "AC": 15}


def test_template_shows_the_classic_mistakes():
    problems, _ = brd_lint.lint(HERE / "starter" / "BRD_template.md")
    assert "FR-01: no 'shall' (not a testable requirement)" in problems
    assert "FR-01: vague word 'user-friendly'" in problems
    assert "FR-01: no acceptance criterion" in problems


def test_removing_an_acceptance_criterion_is_caught(tmp_path):
    text = BRD.read_text(encoding="utf-8").replace("| AC-14 | FR-15 |", "| AC-14 | FR-16 |")
    (tmp_path / "b.md").write_text(text, encoding="utf-8")
    assert "FR-15: no acceptance criterion" in brd_lint.lint(tmp_path / "b.md")[0]


def test_requirements_csv_is_current(tmp_path):
    rows = export_requirements.export(BRD, tmp_path / "r.csv")
    assert len(rows) == 29 and rows[0]["acceptance"] == "AC-01"
    assert (tmp_path / "r.csv").read_text(encoding="utf-8") == (HERE / "final" / "requirements.csv").read_text(encoding="utf-8")
