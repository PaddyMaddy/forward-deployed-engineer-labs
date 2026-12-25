"""Spec trace: every requirement in SPEC*.md must be proved by at least one test marked @pytest.mark.req("REQ-n").

Usage: python spec_trace.py [SPEC.md] [tests/]     exit code 1 when a requirement has no test (CI gate).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REQ = re.compile(r"^- (REQ-\d+):", re.MULTILINE)
MARK = re.compile(r"""req\(\s*["'](REQ-\d+)["']\s*\)""")


def trace(spec: Path, tests: Path) -> dict[str, list[str]]:
    reqs = {r: [] for r in REQ.findall(spec.read_text(encoding="utf-8"))}
    for f in sorted(tests.rglob("test_*.py")):
        lines = f.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            for r in MARK.findall(line):
                test = next((l.split("def ")[1].split("(")[0] for l in lines[i:] if l.lstrip().startswith("def ")), "?")
                reqs.setdefault(r, []).append(f"{f.name}::{test}")
    return reqs


def main() -> int:
    spec = Path(sys.argv[1] if len(sys.argv) > 1 else "SPEC.md")
    tests = Path(sys.argv[2] if len(sys.argv) > 2 else "tests")
    reqs = trace(spec, tests)
    missing = [r for r, t in reqs.items() if not t]
    for r, t in reqs.items():
        print(f"{r:7} {'OK  ' if t else 'MISSING'} {', '.join(t)}")
    print(f"{len(reqs) - len(missing)}/{len(reqs)} requirements covered by tests")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
