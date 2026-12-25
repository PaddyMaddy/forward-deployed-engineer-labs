"""The gate script itself is tested: it passes on this project and fails for the right reason when a gate is broken."""
import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def copy(tmp_path):
    dst = tmp_path / "proj"
    shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", ".ruff_cache", "test_gates.py"))
    return dst


def gates(folder):
    r = subprocess.run([sys.executable, "gates.py"], cwd=folder, capture_output=True, text=True, check=False)
    return r.returncode, {l[6:40].strip(): l[:4] for l in r.stdout.splitlines() if l[:4] in ("PASS", "FAIL")}


@pytest.mark.skipif(importlib.util.find_spec("ruff") is None, reason="ruff not installed")
def test_all_gates_pass(copy):
    rc, res = gates(copy)
    assert rc == 0 and set(res.values()) == {"PASS"}


def test_unapproved_plan_stops_the_pr(copy):
    p = copy / "PLAN.md"
    p.write_text(p.read_text().replace("Status: Approved by Paddy on 2026-11-26", "Status: Pending human approval"))
    rc, res = gates(copy)
    assert rc == 1 and res["2 agent plan approved by a human"] == "FAIL"


def test_a_leaked_key_is_caught(copy):
    fake = "sk" + "-proj-" + "X" * 24                      # built at run time: no key-shaped text in this file
    (copy / "triage" / "config.py").write_text(f'API_KEY = "{fake}"\n')
    rc, res = gates(copy)
    assert rc == 1 and res["6 no secrets in the tree"] == "FAIL"


def test_a_password_is_caught(copy):
    (copy / "triage" / "config.py").write_text('DB_PASS' + 'WORD = "' + "x" * 12 + '"\n')
    rc, res = gates(copy)
    assert rc == 1 and res["6 no secrets in the tree"] == "FAIL"


def test_requirement_without_test(copy):
    s = copy / "SPEC.md"
    s.write_text(s.read_text() + "- REQ-5: Tickets from VIP callers notify the duty manager.\n")
    rc, res = gates(copy)
    assert rc == 1 and res["3 every requirement has a test"] == "FAIL"
