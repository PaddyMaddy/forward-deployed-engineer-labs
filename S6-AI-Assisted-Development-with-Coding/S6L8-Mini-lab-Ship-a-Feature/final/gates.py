"""Local review gates for an agent-made change. Run before opening a pull request; CI runs the same script.

    python gates.py            exit code 1 when any gate fails

Gates: spec approved by a human, agent plan approved by a human, every requirement traced to a test, tests green,
lint clean, no secrets in the working tree, CHANGELOG names the spec. The pull-request review (CODEOWNERS) and the
production approval (GitHub environment) are the two human gates that follow on GitHub.
"""
from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
from pathlib import Path

import spec_trace

ROOT = Path(__file__).resolve().parent
SECRET = re.compile(r"(sk-(proj-|ant-)?[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
                    r"|(?i:password|passwd)[\"']?\s*[:=]\s*[\"'][^\"'\s]{8,}[\"'])")
SKIP = {".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache"}


def status_line(path: Path) -> str:
    if not path.exists():
        return f"{path.name} missing"
    m = re.search(r"^Status: (.+)$", path.read_text(encoding="utf-8"), re.MULTILINE)
    return m.group(1) if m else "missing"


def gate_spec() -> tuple[bool, str]:
    s = status_line(ROOT / "SPEC.md")
    return s.startswith("Approved by "), s


def gate_plan() -> tuple[bool, str]:
    s = status_line(ROOT / "PLAN.md")
    return s.startswith("Approved by "), s


def gate_trace() -> tuple[bool, str]:
    reqs = spec_trace.trace(ROOT / "SPEC.md", ROOT / "tests")
    missing = [r for r, t in reqs.items() if not t]
    return not missing, f"{len(reqs) - len(missing)}/{len(reqs)} requirements have tests" + (f"; missing {', '.join(missing)}" if missing else "")


def gate_tests() -> tuple[bool, str]:
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=ROOT, capture_output=True, text=True, check=False)
    return r.returncode == 0, (r.stdout.strip().splitlines() or ["no output"])[-1]


def gate_lint() -> tuple[bool, str]:
    if importlib.util.find_spec("ruff") is None:
        return False, "ruff not installed (pip install ruff)"
    r = subprocess.run([sys.executable, "-m", "ruff", "check", "--quiet", "."], cwd=ROOT, capture_output=True, text=True, check=False)
    return r.returncode == 0, "ruff: no problems" if r.returncode == 0 else r.stdout.strip().splitlines()[0]


def gate_secrets() -> tuple[bool, str]:
    hits = []
    for p in ROOT.rglob("*"):
        if p.is_file() and not SKIP.intersection(p.parts) and p.suffix not in (".pyc",):
            try:
                if SECRET.search(p.read_text(encoding="utf-8")):
                    hits.append(str(p.relative_to(ROOT)))
            except UnicodeDecodeError:
                continue
    return not hits, "no secrets found" if not hits else "possible secret in " + ", ".join(sorted(hits))


def gate_changelog() -> tuple[bool, str]:
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    unreleased = text.split("## [Unreleased]", 1)[1].split("\n## [", 1)[0] if "## [Unreleased]" in text else ""
    spec = re.search(r"SPEC-\d+", (ROOT / "SPEC.md").read_text(encoding="utf-8")).group(0)
    return spec in unreleased, f"{spec} {'is' if spec in unreleased else 'is NOT'} under [Unreleased]"


GATES = [("1 spec approved by a human", gate_spec), ("2 agent plan approved by a human", gate_plan),
         ("3 every requirement has a test", gate_trace), ("4 tests pass", gate_tests), ("5 lint clean", gate_lint),
         ("6 no secrets in the tree", gate_secrets), ("7 changelog names the spec", gate_changelog)]


def main() -> int:
    bad = 0
    for name, fn in GATES:
        ok, detail = fn()
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {name:34} {detail}")
    print("Ready for human review (open the pull request)." if not bad else f"{bad} gate(s) failed: fix them before the pull request.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
