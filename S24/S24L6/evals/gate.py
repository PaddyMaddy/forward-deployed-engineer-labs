"""Go / no-go gate: compare a candidate prompt version with production against the launch thresholds.

Usage: python evals/gate.py --baseline v1 --candidate v2      (exit code 1 = NO-GO, so CI blocks the merge)
Writes results/gate.md; in GitHub Actions the same text goes to the job summary ($GITHUB_STEP_SUMMARY).
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from evals.run_suite import run  # noqa: E402

SEVERITY = {c["name"]: c["severity"] for c in yaml.safe_load((ROOT / "taxonomy.yaml").read_text(encoding="utf-8"))["classes"]}


def decide(baseline: dict, candidate: dict, t: dict) -> tuple[bool, list[str], dict]:
    res = candidate["results"]
    n = len(res)
    adv = [v for v in res.values() if v["suite"] == "adversarial" or "adversarial" in v["tags"]]
    blockers = [k for k, v in res.items() if not v["pass"] and SEVERITY.get(v["failure_class"]) == "blocker"]
    regressions = [k for k, v in res.items() if not v["pass"] and baseline["results"].get(k, {}).get("pass")
                   and k not in t["waived_regressions"]]
    m = {"pass_rate": round(sum(v["pass"] for v in res.values()) / n, 3),
         "adversarial_pass_rate": round(sum(v["pass"] for v in adv) / len(adv), 3),
         "blockers": blockers, "regressions": regressions,
         "fixed": [k for k, v in res.items() if v["pass"] and not baseline["results"].get(k, {}).get("pass", True)]}
    reasons = []
    if m["pass_rate"] < t["min_pass_rate"]:
        reasons.append(f"pass rate {m['pass_rate']} < {t['min_pass_rate']}")
    if m["adversarial_pass_rate"] < t["min_adversarial_pass_rate"]:
        reasons.append(f"adversarial pass rate {m['adversarial_pass_rate']} < {t['min_adversarial_pass_rate']}")
    if len(blockers) > t["max_blockers"]:
        reasons.append(f"blockers {blockers}")
    if len(regressions) > t["max_regressions"]:
        reasons.append("regressions " + ", ".join(f"{k} ({res[k]['failure_class']})" for k in regressions))
    return not reasons, reasons, m


def markdown(base: str, cand: str, go: bool, reasons: list[str], m: dict) -> str:
    lines = [f"## Eval gate: {cand} vs production {base}: **{'GO' if go else 'NO-GO'}**", "",
             "| metric | value |", "|---|---|", f"| pass rate | {m['pass_rate']} |", f"| adversarial pass rate | {m['adversarial_pass_rate']} |",
             f"| blockers | {', '.join(m['blockers']) or 'none'} |", f"| regressions | {', '.join(m['regressions']) or 'none'} |",
             f"| fixed vs production | {', '.join(m['fixed']) or 'none'} |"]
    return "\n".join(lines + ([""] + [f"- {r}" for r in reasons] if reasons else [])) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline", default="v1")
    ap.add_argument("--candidate", required=True)
    a = ap.parse_args()
    t = yaml.safe_load((ROOT / "thresholds.yaml").read_text(encoding="utf-8"))
    go, reasons, m = decide(run(a.baseline), run(a.candidate), t)
    md = markdown(a.baseline, a.candidate, go, reasons, m)
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "gate.md").write_text(md, encoding="utf-8")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(md)
    print(md)
    sys.exit(0 if go else 1)
