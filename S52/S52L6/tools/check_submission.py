"""Check a mini-lab submission folder: python tools/check_submission.py [folder]  (default: sample-submission)"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ROUNDS = {"decomposition", "customer", "coding", "behavioral"}
CASE_SECTIONS = ["Context", "My role", "What I built", "Evidence", "What I learned"]


def check(folder: Path) -> list[str]:
    p = []
    readme = folder / "portfolio" / "README.md"
    if not readme.exists():
        return ["portfolio/README.md missing"]
    projects = re.findall(r"^\| \[([^\]]+)\]\((docs/case-studies/[^)]+)\)", readme.read_text(encoding="utf-8"), re.M)
    if len(projects) < 3:
        p.append(f"README lists {len(projects)} projects (need 3)")
    for name, link in projects:
        cs = folder / "portfolio" / link
        if not cs.exists():
            p.append(f"case study missing for {name}: {link}")
            continue
        heads = re.findall(r"^## (.+)$", cs.read_text(encoding="utf-8"), re.M)
        p += [f"{link}: section '{s}' missing" for s in CASE_SECTIONS if s not in heads]
    reports = list((folder / "portfolio" / "eval-reports").glob("*.json"))
    if len(reports) < len(projects):
        p.append(f"{len(reports)} eval reports for {len(projects)} projects")
    for r in reports:
        d = json.loads(r.read_text(encoding="utf-8"))
        if not {"project", "kind", "metrics", "gate", "cases"} <= set(d):
            p.append(f"{r.name}: missing keys")
    cards = yaml.safe_load((folder / "rounds" / "scorecards.yaml").read_text(encoding="utf-8")) if (folder / "rounds" / "scorecards.yaml").exists() else []
    missing = ROUNDS - {c["round"] for c in cards}
    if missing:
        p.append(f"scorecards missing rounds: {sorted(missing)}")
    stars = folder / "rounds" / "star-stories.md"
    n = len(re.findall(r"\*\*Result:\*\*", stars.read_text(encoding="utf-8"))) if stars.exists() else 0
    if n < 4:
        p.append(f"{n} STAR stories with a Result (need 4)")
    slides = folder / "talk" / "architecture-talk.md"
    if not slides.exists() or slides.read_text(encoding="utf-8").count("\n---\n") < 9:
        p.append("talk/architecture-talk.md needs at least 10 slides")
    if not (folder / "talk" / "speaker-notes.md").exists():
        p.append("talk/speaker-notes.md missing")
    return p


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "sample-submission"
    problems = check(folder)
    print("\n".join(problems) if problems else f"{folder.name}: all 6 deliverables present and complete")
    sys.exit(1 if problems else 0)
