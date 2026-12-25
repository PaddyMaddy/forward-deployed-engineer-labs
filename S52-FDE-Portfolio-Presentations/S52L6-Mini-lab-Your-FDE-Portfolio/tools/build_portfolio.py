"""Build and check the portfolio: python tools/build_portfolio.py
1. turns eval-reports/*.json into docs/eval-reports.md (one section per project)
2. checks every relative link in README.md and docs/ points to a file (and anchor) that exists
3. checks for things that must never be in a public portfolio: key-shaped strings, real-client markers
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECRET = re.compile(r"(sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
NOT_PUBLIC = re.compile(r"\b(confidential|internal only|do not share)\b", re.I)
LINK = re.compile(r"\]\(([^)#\s]+)?(#[^)\s]+)?\)")


def build_reports() -> Path:
    out = ["# Evaluation reports", "", "Numbers come from the projects' own evaluation runs on sample data.", ""]
    for p in sorted((ROOT / "eval-reports").glob("*.json")):
        r = json.loads(p.read_text(encoding="utf-8"))
        out += [f"## {r['project']}", "", f"{r['kind']}, {r['cases']} cases, gate: **{r['gate']}**", "", "| Metric | Value |", "|---|---|"]
        out += [f"| {k} | {v} |" for k, v in r["metrics"].items()] + [""]
    target = ROOT / "docs" / "eval-reports.md"
    target.write_text("\n".join(out), encoding="utf-8")
    return target


def anchors(md: Path) -> set[str]:
    return {"#" + re.sub(r"[^a-z0-9 -]", "", h.lower()).strip().replace(" ", "-") for h in re.findall(r"^#+ (.+)$", md.read_text(encoding="utf-8"), re.M)}


def check() -> list[str]:
    problems = []
    for md in [ROOT / "README.md", *sorted((ROOT / "docs").rglob("*.md")), *sorted((ROOT / "talks").glob("*.md"))]:
        text = md.read_text(encoding="utf-8")
        for path, anchor in LINK.findall(text):
            if path.startswith(("http://", "https://", "mailto:")):
                continue
            target = (md.parent / path).resolve() if path else md
            if not target.exists():
                problems.append(f"{md.relative_to(ROOT)}: broken link {path}")
            elif anchor and target.suffix == ".md" and anchor not in anchors(target):
                problems.append(f"{md.relative_to(ROOT)}: missing anchor {path}{anchor}")
        if SECRET.search(text):
            problems.append(f"{md.relative_to(ROOT)}: key-shaped string")
        if NOT_PUBLIC.search(text):
            problems.append(f"{md.relative_to(ROOT)}: marked not for public sharing")
    return problems


if __name__ == "__main__":
    print("wrote", build_reports().relative_to(ROOT))
    problems = check()
    print("\n".join(problems) if problems else "portfolio OK: links, anchors and content checks passed")
    sys.exit(1 if problems else 0)
