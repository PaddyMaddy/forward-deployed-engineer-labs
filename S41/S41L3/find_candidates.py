"""Turn an engagement workaround log into ranked productization candidates.

    python find_candidates.py data/workarounds.csv data/themes.yaml
Scoring (RICE-style, documented in the memo): reach = clients hit, impact = hours spent per client,
confidence = 1.0 when 3+ clients, 0.8 for 2, 0.5 for 1; effort = engineering weeks estimated by the team.
score = reach * impact * confidence / effort. Themes seen at only one client are DISCARD (keep as a field note).
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict

import yaml

EFFORT_WEEKS = {  # team estimates (sample)
    "Enterprise API pagination and retries (ServiceNow, SAP)": 3,
    "Golden-question evals done by hand": 4,
    "Enterprise SSO for internal assistants": 2,
    "Document cleaning before chunking": 5,
    "Cost and latency telemetry per request": 2,
}


def classify(text: str, themes: list[dict]) -> str:
    low = text.lower()
    for t in themes:
        if any(k in low for k in t["keywords"]):
            return t["name"]
    return "Unclassified (one-off)"


def candidates(rows: list[dict], themes: list[dict]) -> list[dict]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        groups[classify(r["workaround"], themes)].append(r)
    ideas = {t["name"]: t["product_idea"] for t in themes}
    out = []
    for name, items in groups.items():
        clients = sorted({r["client"] for r in items})
        hours = sum(float(r["hours"]) for r in items)
        reach = len(clients)
        confidence = 1.0 if reach >= 3 else 0.8 if reach == 2 else 0.5
        effort = EFFORT_WEEKS.get(name, 4)
        score = round(reach * (hours / reach) * confidence / effort, 1)
        out.append({"theme": name, "workarounds": len(items), "clients": reach, "hours": hours, "score": score,
                    "decision": "PRODUCTIZE" if reach >= 3 and score >= 4 else "WATCH" if reach == 2 else "DISCARD",
                    "idea": ideas.get(name, "None: client-specific"), "ids": [r["id"] for r in items]})
    return sorted(out, key=lambda c: (-c["score"], c["theme"]))


def main(csv_path: str, themes_path: str) -> list[dict]:
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))
    themes = yaml.safe_load(open(themes_path, encoding="utf-8"))["themes"]
    cands = candidates(rows, themes)
    print(f"{len(rows)} workarounds, {len({r['engagement'] for r in rows})} engagements, {sum(float(r['hours']) for r in rows):.0f} hours")
    print(f"{'score':>6} {'decision':<11} {'clients':>7} {'hours':>6}  theme")
    for c in cands:
        print(f"{c['score']:>6} {c['decision']:<11} {c['clients']:>7} {c['hours']:>6.0f}  {c['theme']}  [{', '.join(c['ids'])}]")
    return cands


if __name__ == "__main__":
    main(*(sys.argv[1:3] or ["data/workarounds.csv", "data/themes.yaml"]))
