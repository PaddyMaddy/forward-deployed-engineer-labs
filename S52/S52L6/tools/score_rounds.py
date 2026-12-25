"""Summarise mock-round scorecards: python tools/score_rounds.py [scorecards.yaml]
Prints the average per round, the three weakest criteria to practice next, and HIRE / LEAN HIRE / NOT YET."""
from __future__ import annotations

import sys
from pathlib import Path

import yaml


def summarise(cards: list[dict]) -> dict:
    per_round = {c["round"]: round(sum(c["scores"].values()) / len(c["scores"]), 2) for c in cards}
    all_scores = [(f"{c['round']}.{k}", v) for c in cards for k, v in c["scores"].items()]
    weakest = [k for k, _ in sorted(all_scores, key=lambda x: (x[1], x[0]))[:3]]
    overall = round(sum(per_round.values()) / len(per_round), 2)
    verdict = "HIRE" if overall >= 3.5 and min(per_round.values()) >= 3 else "LEAN HIRE" if overall >= 3 else "NOT YET"
    return {"per_round": per_round, "overall": overall, "practice_next": weakest, "verdict": verdict}


if __name__ == "__main__":
    path = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "rounds" / "scorecards.yaml")
    s = summarise(yaml.safe_load(path.read_text(encoding="utf-8")))
    for r, v in s["per_round"].items():
        print(f"{r:<14} {v}")
    print(f"overall        {s['overall']}  -> {s['verdict']}")
    print("practice next:", ", ".join(s["practice_next"]))
