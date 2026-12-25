"""Calibrate the judge against human labels before trusting it: agreement, Cohen's kappa, and two bias checks.

Human labels: data/human_labels.csv (Maddy graded 24 answers pass/fail, blind to the judge).
Usage: python evals/calibrate.py [--judge heuristic|openai]
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from evals.judge import get_judge, weighted  # noqa: E402


def cohen_kappa(a: list[bool], b: list[bool]) -> float:
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def calibrate(judge, labels_path: Path) -> dict:
    rows = list(csv.DictReader(labels_path.open(encoding="utf-8")))
    human, machine, lengths = [], [], []
    for r in rows:
        scores = judge.score(r["question"], r["reference"], r["answer"])
        machine.append(weighted(scores)[1])
        human.append(r["human_pass"] == "1")
        lengths.append(len(r["answer"]))
    tp = sum(h and m for h, m in zip(human, machine)); tn = sum(not h and not m for h, m in zip(human, machine))
    fp = sum(m and not h for h, m in zip(human, machine)); fn = sum(h and not m for h, m in zip(human, machine))
    median = sorted(lengths)[len(lengths) // 2]
    long_ = [i for i, n in enumerate(lengths) if n > median]
    def rate(idx, xs): return round(sum(xs[i] for i in idx) / len(idx), 2) if idx else 0.0
    return {"n": len(rows), "agreement": round((tp + tn) / len(rows), 3), "cohen_kappa": round(cohen_kappa(human, machine), 3),
            "confusion": {"judge_pass_human_pass": tp, "judge_fail_human_fail": tn, "judge_pass_human_fail": fp, "judge_fail_human_pass": fn},
            "length_bias": {"judge_pass_rate_long": rate(long_, machine), "human_pass_rate_long": rate(long_, human)},
            "disagreements": [r["id"] for r, h, m in zip(rows, human, machine) if h != m]}


def position_bias(judge, pairs_path: Path) -> dict:
    """Pairwise check: ask A-vs-B, then the same pair as B-vs-A. A fair judge picks the same answer both times."""
    rows = list(csv.DictReader(pairs_path.open(encoding="utf-8")))
    flips = []
    for r in rows:
        w1 = judge.prefer(r["question"], r["reference"], r["answer_a"], r["answer_b"])
        w2 = judge.prefer(r["question"], r["reference"], r["answer_b"], r["answer_a"])
        if (w1 == "first") != (w2 == "second"):
            flips.append(r["id"])
    return {"pairs": len(rows), "same_winner_after_swap": len(rows) - len(flips), "flipped": flips}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--judge", default="heuristic", choices=["heuristic", "openai"])
    a = ap.parse_args()
    j = get_judge(a.judge)
    res = calibrate(j, ROOT / "data" / "human_labels.csv")
    for k, v in res.items():
        print(f"{k:>14}: {v}")
    print(f"{'position_bias':>14}: {position_bias(j, ROOT / 'data' / 'pairs.csv')}")
    print("verdict: trust the judge for this rubric" if res["cohen_kappa"] >= 0.6 else
          "verdict: do NOT trust the judge yet: fix the rubric or prompt, re-label, re-run")
