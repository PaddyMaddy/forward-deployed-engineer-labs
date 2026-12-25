"""ai_spec_check.py: is an AI technical specification complete enough to build and test from?
Sections present; a model table with at least two candidates and a decision for each (one primary); at least three
numeric thresholds in the evaluation strategy.
Usage:  python tools/ai_spec_check.py final/AI_Spec_PriorAuth_v1.0.md"""
import re
import sys
from pathlib import Path

SECTIONS = ["Task", "Model selection", "Prompt design", "Confidence", "Escalation and fallbacks", "Retrieval", "Tools and agents",
            "Evaluation strategy", "Privacy and safety", "Monitoring"]


def section(text, name):
    m = re.search(rf"^## \d+\. {re.escape(name)}.*?\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1).strip() if m else None


def check(path):
    text = Path(path).read_text(encoding="utf-8")
    gaps = [f"missing section: {s}" for s in SECTIONS if section(text, s) is None]
    models = [r for r in re.findall(r"^\|(.+)\|$", section(text, "Model selection") or "", re.M) if not set(r) <= set("-| ")][1:]
    if len(models) < 2:
        gaps.append(f"model table has {len(models)} candidate(s) (need at least 2)")
    if models and not any("primary" in r.lower() for r in models):
        gaps.append("no candidate is marked Primary")
    gaps += [f"model '{r.split('|')[0].strip()}' has no decision" for r in models if not r.split("|")[-1].strip()]
    thresholds = re.findall(r"at least \d+(\.\d+)?%|\d+(\.\d+)?% of", section(text, "Evaluation strategy") or "")
    if len(thresholds) < 3:
        gaps.append(f"evaluation strategy has {len(thresholds)} numeric threshold(s) (need at least 3)")
    return gaps


if __name__ == "__main__":
    gaps = check(sys.argv[1])
    print("AI SPEC OK" if not gaps else f"{len(gaps)} gap(s):")
    for g in gaps:
        print("  -", g)
    sys.exit(1 if gaps else 0)
