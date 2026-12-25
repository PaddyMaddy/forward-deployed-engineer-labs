"""Lab health check: tools, keys and accounts for the whole course, in one report.

Usage:
  python lab_health.py           offline checks: tools on PATH, keys present (never printed), .env not tracked by git
  python lab_health.py --live    also calls each provider's free "list models" endpoint and the ServiceNow instance
Exit code 0 = everything required is OK.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass

import httpx
from dotenv import load_dotenv

REQUIRED_TOOLS = ["python", "uv", "git", "node", "docker"]
OPTIONAL_TOOLS = ["code", "ollama", "aws", "az", "gcloud"]
KEYS = ["OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY"]


@dataclass
class Check:
    area: str
    name: str
    ok: bool
    detail: str
    required: bool = True


def check_tools() -> list[Check]:
    out = []
    for name in REQUIRED_TOOLS + OPTIONAL_TOOLS:
        path = shutil.which(name) or (sys.executable if name == "python" else None)
        out.append(Check("tool", name, bool(path), "found" if path else "not on PATH", name in REQUIRED_TOOLS))
    return out


def check_keys() -> list[Check]:
    out = []
    for k in KEYS:
        v = os.getenv(k, "")
        looks_ok = len(v) >= 20 and " " not in v
        out.append(Check("key", k, looks_ok, "set (hidden)" if looks_ok else ("missing" if not v else "looks malformed"), False))
    return out


def check_env_not_tracked() -> Check:
    if not os.path.exists(".env"):
        return Check("git", ".env", True, "no .env here", False)
    r = subprocess.run(["git", "ls-files", "--error-unmatch", ".env"], capture_output=True, text=True)
    tracked = r.returncode == 0
    return Check("git", ".env", not tracked, "TRACKED BY GIT: remove it and rotate the keys" if tracked else "not tracked")


def live_checks(client: httpx.Client) -> list[Check]:
    calls = {
        "OPENAI_API_KEY": ("OpenAI", "https://api.openai.com/v1/models", lambda k: {"Authorization": f"Bearer {k}"}),
        "ANTHROPIC_API_KEY": ("Anthropic", "https://api.anthropic.com/v1/models",
                              lambda k: {"Authorization": f"Bearer {k}", "anthropic-version": "2026-10-21"}),
        "GEMINI_API_KEY": ("Gemini", "https://generativelanguage.googleapis.com/v1beta/models",
                           lambda k: {"x-goog-api-key": k}),
    }
    out = []
    for env, (name, url, headers) in calls.items():
        key = os.getenv(env, "")
        if not key:
            out.append(Check("api", name, False, "skipped: no key", False))
            continue
        try:
            r = client.get(url, headers=headers(key))
            out.append(Check("api", name, r.status_code == 200, f"HTTP {r.status_code}", False))
        except httpx.HTTPError as e:
            out.append(Check("api", name, False, type(e).__name__, False))
    base = os.getenv("SN_INSTANCE_URL", "").rstrip("/")
    if base:
        try:
            r = client.get(f"{base}/api/now/table/incident", params={"sysparm_limit": 1},
                           auth=(os.getenv("SN_USER", ""), os.getenv("SN_PASSWORD", "")))
            out.append(Check("api", "ServiceNow", r.status_code == 200, f"HTTP {r.status_code}", False))
        except httpx.HTTPError as e:
            out.append(Check("api", "ServiceNow", False, type(e).__name__, False))
    return out


def report(checks: list[Check]) -> int:
    bad = [c for c in checks if c.required and not c.ok]
    for c in checks:
        mark = "OK  " if c.ok else ("FAIL" if c.required else "warn")
        print(f"[{mark}] {c.area:<5} {c.name:<18} {c.detail}")
    print(f"\n{sum(c.ok for c in checks)}/{len(checks)} checks OK, {len(bad)} required failure(s)")
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--live", action="store_true", help="also call the provider APIs (free list-models calls)")
    args = ap.parse_args(argv)
    load_dotenv()
    checks = check_tools() + check_keys() + [check_env_not_tracked()]
    if args.live:
        with httpx.Client(timeout=15) as client:
            checks += live_checks(client)
    return report(checks)


if __name__ == "__main__":
    sys.exit(main())
