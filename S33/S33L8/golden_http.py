"""Golden master over HTTP: record what the legacy build answers, later check the upgraded build against the file.
(The same comparison as equivalence_test.py, but the legacy app does not have to run at the same time.)

    python golden_http.py record http://127.0.0.1:8080      -> golden/responses.json
    python golden_http.py check  http://127.0.0.1:8081
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from equivalence_test import call

GOLDEN = Path("golden/responses.json")


def record(base: str, cases: list[dict]) -> int:
    GOLDEN.parent.mkdir(exist_ok=True)
    GOLDEN.write_text(json.dumps({c["name"]: call(base, c) for c in cases}, indent=1))
    return len(cases)


def check(base: str, cases: list[dict]) -> list[str]:
    golden = json.loads(GOLDEN.read_text())
    out = []
    for c in cases:
        got = list(call(base, c))
        if got != golden[c["name"]]:
            out.append(f"{c['name']}: expected {json.dumps(golden[c['name']])[:120]} got {json.dumps(got)[:120]}")
    return out


if __name__ == "__main__":
    mode, base = sys.argv[1], sys.argv[2]
    cases = json.loads(Path("cases.json").read_text())
    if mode == "record":
        print(f"recorded {record(base, cases)} responses from {base} -> {GOLDEN.as_posix()}")
    else:
        diffs = check(base, cases)
        print(f"checked {len(cases)} requests against {GOLDEN.as_posix()}: {len(diffs)} differences")
        for d in diffs:
            print("  " + d)
        sys.exit(1 if diffs else 0)
