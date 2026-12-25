import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
sys.path.insert(0, str(HERE / "github"))
import backlog_lint  # noqa: E402
import backlog_to_gh  # noqa: E402
import sprint_metrics  # noqa: E402


def test_backlog_is_ready_to_import():
    problems, epics = backlog_lint.lint(HERE / "backlog" / "claimpilot_backlog.csv")
    assert problems == []
    assert sum(n for n, _ in epics.values()) == 22 and sum(p for _, p in epics.values()) == 97


def test_lint_catches_a_child_before_its_parent(tmp_path):
    rows = (HERE / "backlog" / "claimpilot_backlog.csv").read_text(encoding="utf-8").split("\n6,Story", 1)
    bad = rows[0].replace("\n1,Epic", "\n99,Epic") + "\n6,Story" + rows[1]
    (tmp_path / "b.csv").write_text(bad, encoding="utf-8")
    problems, _ = backlog_lint.lint(tmp_path / "b.csv")
    assert any("Parent 1 is missing or comes later" in p for p in problems)


def test_github_commands():
    cmds = backlog_to_gh.commands(HERE / "backlog" / "claimpilot_backlog.csv", "paddymaddy/claimpilot", "paddymaddy")
    assert cmds[0] == "gh project create --owner paddymaddy --title 'ClaimPilot delivery'"
    assert sum(c.startswith("gh issue create") for c in cmds) == 22


def test_sprint1_metrics():
    m = sprint_metrics.metrics(HERE / "data" / "sprint1_export.csv", HERE / "data" / "sprint1.json")
    assert (m["committed"], m["done_committed"], m["velocity"], m["completion"]) == (25, 17, 20, 68.0)
    assert m["actual"] == [25, 25, 23, 23, 23, 18, 18, 13, 13, 8, 8]
    assert sprint_metrics.report(m) == (HERE / "reports" / "sprint1_report.md").read_text(encoding="utf-8")
