"""weighted_score.py: rank options from a criteria x options CSV (scores 1-5, weights summing to 1).

Usage:  python tools/weighted_score.py review/adr0002_options.csv
A gate criterion can knock an option out: any option scoring 1 on the first criterion is marked EXCLUDED.
"""
import csv
import sys
from decimal import Decimal


def score(path):
    with open(path, encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh))
    head, body = rows[0], rows[1:]
    weights = [Decimal(r[1]) for r in body]
    if sum(weights) != Decimal("1"):
        raise ValueError(f"weights add up to {sum(weights)}, not 1")
    results = []
    for j, option in enumerate(head[2:], start=2):
        total = sum(Decimal(r[1]) * Decimal(r[j]) for r in body)
        excluded = body[0][j] == "1"
        results.append((option, total.quantize(Decimal("0.01")), excluded))
    return sorted(results, key=lambda r: (r[2], -r[1]))


if __name__ == "__main__":
    for rank, (option, total, excluded) in enumerate(score(sys.argv[1]), 1):
        print(f"{rank}. {option:<32} {total}" + ("  EXCLUDED (fails the gate criterion)" if excluded else ""))
