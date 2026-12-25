"""Run the same requests against the legacy build and the upgraded build and compare what clients would see.
    python equivalence_test.py http://127.0.0.1:8080 http://127.0.0.1:8081
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import httpx

IGNORE = {"timestamp", "trace"}          # allowed to differ between runs and versions


def norm(v):
    if isinstance(v, dict):
        return {k: norm(x) for k, x in sorted(v.items()) if k not in IGNORE}
    if isinstance(v, list):
        return [norm(x) for x in v]
    return v


def call(base: str, c: dict):
    r = httpx.request(c["method"], base + c["path"], json=c.get("body"), timeout=10)
    try:
        body = r.json()
    except ValueError:
        body = r.text
    return r.status_code, norm(body)


def main(old: str, new: str, cases_file: str = "cases.json") -> int:
    bad = 0
    for c in json.loads(Path(cases_file).read_text()):
        a, b = call(old, c), call(new, c)
        same = a == b
        bad += not same
        print(f"{'SAME' if same else 'DIFF'}  {c['name']:<26} legacy {a[0]}  new {b[0]}")
        if not same:
            print(f"      legacy: {json.dumps(a[1])[:160]}\n      new:    {json.dumps(b[1])[:160]}")
    print(f"{len(json.loads(Path(cases_file).read_text())) - bad} same, {bad} different")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1], sys.argv[2]) else 0)
