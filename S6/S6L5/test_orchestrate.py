import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git not installed")


def run(tmp_path, *flags):
    r = subprocess.run([sys.executable, str(HERE / "orchestrate.py"), "--work", str(tmp_path / "work"), *flags],
                       capture_output=True, text=True, check=False)
    return r.returncode, r.stdout


def status(out, task):
    row = next(line for line in out.splitlines() if line.startswith(task + " "))
    return row.split(" | ")[-1]


def test_three_lanes_merge_cleanly(tmp_path):
    rc, out = run(tmp_path)
    assert rc == 0, out
    assert [status(out, t) for t in ("priority", "export", "docs")] == ["merged"] * 3
    assert re.search(r"integration branch: 14 passed", out)


def test_rogue_task_is_blocked_by_the_lane_check(tmp_path):
    rc, out = run(tmp_path, "--with-rogue")
    assert rc == 0
    assert status(out, "rogue") == "blocked: outside lane README.md"


def test_without_lanes_the_rogue_task_conflicts(tmp_path):
    rc, out = run(tmp_path, "--with-rogue", "--no-lanes")
    assert rc == 0
    assert status(out, "rogue").startswith("conflict in ")
