"""Prompt registry: prompts are versioned files; prompts.lock.json pins the reviewed hash of each.
python llmops/registry.py check   -> fails if a prompt changed without a version bump and a lock update (CI runs this)
python llmops/registry.py lock    -> after review, write the new hashes"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import yaml

DIR = Path(__file__).resolve().parent / "prompts"
LOCK = Path(__file__).resolve().parent / "prompts.lock.json"


def load() -> dict[str, dict]:
    out = {}
    for p in sorted(DIR.glob("*.yaml")):
        d = yaml.safe_load(p.read_text(encoding="utf-8"))
        d["sha256"] = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
        out[d["id"]] = d
    return out


def check() -> list[str]:
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    problems = []
    for pid, d in load().items():
        pinned = lock.get(pid)
        if pinned is None:
            problems.append(f"{pid}: not in the lock file")
        elif pinned["sha256"] != d["sha256"]:
            problems.append(f"{pid}: changed since v{pinned['version']} was reviewed" + ("" if d["version"] > pinned["version"] else " (and the version was not bumped)"))
    return problems


def lock() -> None:
    LOCK.write_text(json.dumps({pid: {"version": d["version"], "sha256": d["sha256"]} for pid, d in load().items()}, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:] == ["lock"]:
        lock()
        print("locked", ", ".join(f"{k} v{v['version']}" for k, v in load().items()))
    else:
        problems = check()
        print("\n".join(problems) or "prompts match the reviewed lock")
        sys.exit(1 if problems else 0)
