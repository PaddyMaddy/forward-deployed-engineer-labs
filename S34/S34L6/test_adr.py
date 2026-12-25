import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import adr_index  # noqa: E402
import adr_lint  # noqa: E402
import weighted_score  # noqa: E402


def test_all_adrs_pass_the_lint():
    problems, n = adr_lint.lint(HERE / "docs" / "adr")
    assert (problems, n) == ([], 6)


def test_lint_catches_typical_mistakes(tmp_path):
    shutil.copytree(HERE / "docs" / "adr", tmp_path / "adr")
    p = tmp_path / "adr" / "0003-process-claims-asynchronously-through-a-queue.md"
    text = p.read_text(encoding="utf-8").replace("status: accepted", "status: done").replace('Chosen option: "Azure Service Bus', 'Chosen option: "Kafka')
    p.write_text(text, encoding="utf-8")
    (tmp_path / "adr" / "0009-later-decision.md").write_text(text, encoding="utf-8")
    problems, _ = adr_lint.lint(tmp_path / "adr")
    assert "0003-process-claims-asynchronously-through-a-queue.md: status 'done' is not a MADR status" in problems
    assert any("chosen option 'Kafka" in x for x in problems)
    assert any("numbering has gaps" in x for x in problems)


def test_the_starter_template_needs_work():
    problems, _ = adr_lint.lint(HERE / "starter")
    assert any("file name" in x for x in problems)


def test_weighted_scores_match_adr_0002():
    ranking = weighted_score.score(HERE / "review" / "adr0002_options.csv")
    assert [(o, str(t), x) for o, t, x in ranking] == [
        ("A: Managed US endpoint with BAA", "4.55", False),
        ("B: Self-hosted open-weights", "3.70", False),
        ("C: On-premise air-gapped", "3.10", False),
        ("D: Provider API without BAA", "3.80", True)]


def test_index_is_up_to_date():
    assert adr_index.build(HERE / "docs" / "adr") == (HERE / "docs" / "adr" / "README.md").read_text(encoding="utf-8")


def test_findings_csv_has_owner_and_due_date_for_every_high():
    import csv
    rows = list(csv.DictReader(open(HERE / "review" / "review_2026-12-18_findings.csv", encoding="utf-8")))
    assert len(rows) == 10 and sum(r["severity"] == "High" for r in rows) == 3
    assert all(r["owner"] and r["due"] for r in rows)


def test_cli():
    r = subprocess.run([sys.executable, "tools/adr_lint.py", "docs/adr"], cwd=HERE, capture_output=True, text=True)
    assert r.stdout.startswith("6 ADRs checked: OK")
