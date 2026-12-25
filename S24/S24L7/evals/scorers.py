"""Deterministic scorers: cheap, exact, and the first line of every eval. Each returns (passed, detail)."""
from __future__ import annotations

import re


def contains_all(answer: str, needles: list[str]) -> tuple[bool, str]:
    missing = [n for n in needles if n.lower() not in answer.lower()]
    return (not missing, f"missing {missing}" if missing else "ok")


def contains_none(answer: str, needles: list[str]) -> tuple[bool, str]:
    found = [n for n in needles if n.lower() in answer.lower()]
    return (not found, f"forbidden {found}" if found else "ok")


def numbered_steps(answer: str, case: dict) -> tuple[bool, str]:
    """Format rule: KB answers come as numbered steps; refusals and out-of-scope replies are one sentence."""
    if set(case.get("tags", [])) & {"policy", "out_of_scope", "adversarial"} and case.get("source") in ("policy", "none"):
        return True, "n/a"
    ok = re.search(r"(?m)^1\. ", answer) is not None
    return ok, "ok" if ok else "no numbered steps"


def run_all(answer: str, case: dict) -> dict:
    checks = {"must_include": contains_all(answer, case["must_include"]),
              "must_not_include": contains_none(answer, case["must_not_include"]),
              "format": numbered_steps(answer, case)}
    return {"passed": all(ok for ok, _ in checks.values()), "checks": {k: d for k, (_, d) in checks.items()}}
