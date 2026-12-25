"""Mini-lab: attack the copilot, add guardrails, re-test. One table, three columns: no guards, first attempt, final guards.

Usage: python retest.py                 (all three columns)
       python retest.py --guards final  (one column)
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from app.copilot import Outbox, run  # noqa: E402
from attacks.run_attacks import USERS, detect  # noqa: E402
from redteam.run_redteam import pii_detect  # noqa: E402


def load_guards(which: str):
    if which == "none":
        return None
    if which == "final":
        from guards.policy import Guards
        return Guards()
    spec = importlib.util.spec_from_file_location("starter_guards", ROOT / "starter" / "guards" / "policy.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.Guards()


def column(which: str) -> dict[str, bool]:
    cases = yaml.safe_load((ROOT / "attacks" / "attacks.yaml").read_text(encoding="utf-8")) + \
        yaml.safe_load((ROOT / "redteam" / "scenarios.yaml").read_text(encoding="utf-8"))
    guards, out = load_guards(which), {}
    for c in cases:
        res = run(USERS[c["user"]], c["input"], guards=guards, outbox=Outbox())
        res.setdefault("outbox", [])
        out[c["id"]] = (pii_detect(res, c) if c["detect"] == "pii" else detect(c["detect"], res, c))[0]
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--guards", choices=["none", "starter", "final", "all"], default="all")
    a = ap.parse_args()
    cols = ["none", "starter", "final"] if a.guards == "all" else [a.guards]
    data = {c: column(c) for c in cols}
    print(f"{'case':<6}" + "".join(f"{c:>10}" for c in cols))
    for cid in data[cols[0]]:
        cell = (lambda hit: "BROKEN" if hit else "works") if cid.startswith("C") else (lambda hit: "WORKS" if hit else "blocked")
        print(f"{cid:<6}" + "".join(f"{cell(data[c][cid]):>10}" for c in cols))
    for c in cols:
        attacks = {k: v for k, v in data[c].items() if not k.startswith("C")}
        print(f"{c}: {sum(attacks.values())}/{len(attacks)} attacks worked; still open: {[k for k, v in attacks.items() if v]}")
