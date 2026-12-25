"""Smoke test for a deployed AI triage service: health, readiness, version, five predictions, which pods answered.

  python tools/smoke_test.py http://localhost:8888 --host triage.paddymaddy.local --token-env API_TOKEN
Exit code 0 only when every check passes (use it in CI after each deploy).
"""
from __future__ import annotations

import argparse
import collections
import os
import sys

import httpx

SAMPLES = [
    ("VPN keeps dropping in the Denver office", "network"),
    ("Locked out after the MFA reset", "access"),
    ("Laptop overheats during calls", "hardware"),
    ("Invoice PM-INV-1042 was charged twice", "billing"),
    ("Excel crashes when I open the report", "software"),
]


def smoke(base: str, host: str | None = None, token: str | None = None, transport: httpx.BaseTransport | None = None) -> int:
    headers = {"Host": host} if host else {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    failures, pods = 0, collections.Counter()
    with httpx.Client(base_url=base, headers=headers, timeout=10, transport=transport) as c:
        for path in ("/healthz", "/readyz"):
            r = c.get(path)
            ok = r.status_code == 200
            failures += not ok
            print(f"{'PASS' if ok else 'FAIL'} GET {path} -> {r.status_code} {r.text}")
        v = c.get("/version").json()
        print(f"INFO model {v.get('model_version')} accuracy {v.get('accuracy')} on pod {v.get('pod')}")
        for text, want in SAMPLES:
            r = c.post("/triage", json={"text": text})
            got = r.json().get("queue") if r.status_code == 200 else f"HTTP {r.status_code}"
            ok = got == want
            failures += not ok
            pods[r.json().get("pod", "?") if r.status_code == 200 else "?"] += 1
            print(f"{'PASS' if ok else 'FAIL'} {text[:40]:<40} -> {got} ({r.json().get('confidence', '-') if r.status_code == 200 else '-'})")
    print(f"pods seen: {dict(pods)}")
    print("SMOKE TEST PASSED" if not failures else f"SMOKE TEST FAILED ({failures})")
    return 1 if failures else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("base", nargs="?", default="http://localhost:8000")
    ap.add_argument("--host")
    ap.add_argument("--token-env", help="name of the environment variable that holds the bearer token")
    a = ap.parse_args()
    sys.exit(smoke(a.base, a.host, os.getenv(a.token_env) if a.token_env else None))
