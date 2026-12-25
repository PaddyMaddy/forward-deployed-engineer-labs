"""Prompt registry checks: each version's file must still match the hash recorded when it was released.

Usage: python evals/prompt_registry.py check     (CI: exit 1 when a released prompt file was edited in place)
       python evals/prompt_registry.py hash      (print the hashes to record for new versions)
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:16]


def check(registry: Path = ROOT / "prompts" / "registry.yaml") -> list[str]:
    reg = yaml.safe_load(registry.read_text(encoding="utf-8"))
    problems = []
    for name, p in reg["prompts"].items():
        for ver, meta in p["versions"].items():
            actual = sha(ROOT / meta["file"])
            status = "OK" if actual == meta["sha256"] else "CHANGED WITHOUT A NEW VERSION"
            print(f"{name} {ver:<3} {meta['file']:<26} {actual}  {status}{'  (production)' if ver == p['production'] else ''}")
            if status != "OK":
                problems.append(f"{name} {ver}")
    return problems


if __name__ == "__main__":
    if sys.argv[1:] == ["hash"]:
        for f in sorted((ROOT / "prompts").glob("support_v*.md")):
            print(f.name, sha(f))
    else:
        bad = check()
        sys.exit(1 if bad else 0)
