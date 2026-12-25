"""Design pack checker: every document has its required sections, ADRs are complete, and every business requirement is
traced to a component and a test (python tools/check_pack.py; exit 1 on any gap)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
REQUIRED = {
    "BRD.md": ["Background and problem", "Goals and success measures", "Scope", "Business requirements", "Stakeholders", "Sign-off"],
    "TDD.md": ["Architecture overview", "Requirements traceability", "Data", "Non-functional requirements", "Integration contracts"],
    "AI_Spec.md": ["Purpose and users", "Inputs and outputs", "Models", "Evaluation and launch thresholds", "Guardrails", "Monitoring"],
    "SOW.md": ["Deliverables", "Timeline", "Team and responsibilities", "Assumptions", "Change control"],
}
ADR_FIELDS = ["Status:", "Date:", "Deciders:", "## Context", "## Decision", "## Consequences"]


def check() -> list[str]:
    gaps = []
    for name, sections in REQUIRED.items():
        text = (DOCS / name).read_text(encoding="utf-8")
        heads = {re.sub(r"^#+\s*(\d+\.\s*)?", "", h).strip() for h in re.findall(r"^#{2,3} .*$", text, re.M)}
        gaps += [f"{name}: missing section '{s}'" for s in sections if s not in heads]
    adrs = sorted((DOCS / "adr").glob("*.md"))
    if not adrs:
        gaps.append("no ADRs in docs/adr")
    for a in adrs:
        t = a.read_text(encoding="utf-8")
        gaps += [f"{a.name}: missing '{x}'" for x in ADR_FIELDS if x not in t]
    brs = sorted(set(re.findall(r"\| (BR-\d\d) \|", (DOCS / "BRD.md").read_text(encoding="utf-8"))))
    tdd = (DOCS / "TDD.md").read_text(encoding="utf-8")
    traced = {m[0]: (m[1].strip(), m[2].strip()) for m in re.findall(r"\| (BR-\d\d) \|([^|]+)\|([^|]+)\|", tdd)}
    for br in brs:
        if br not in traced:
            gaps.append(f"{br} is not traced in TDD.md")
        elif not traced[br][1].startswith("tests/"):
            gaps.append(f"{br} has no test")
    return gaps


def matrix() -> str:
    tdd = (DOCS / "TDD.md").read_text(encoding="utf-8")
    rows = re.findall(r"\| (BR-\d\d) \|([^|]+)\|([^|]+)\|", tdd)
    return "\n".join(f"{b}  {c.strip():<32} {t.strip()}" for b, c, t in rows)


if __name__ == "__main__":
    gaps = check()
    print(matrix())
    print("\n".join(gaps) if gaps else "design pack complete: 4 documents, %d ADRs, every BR traced" % len(list((DOCS / "adr").glob("*.md"))))
    sys.exit(1 if gaps else 0)
