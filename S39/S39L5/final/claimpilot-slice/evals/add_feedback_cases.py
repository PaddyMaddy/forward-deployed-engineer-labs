"""add_feedback_cases.py: turn reviewer corrections into regression eval cases (only lines where the value changed).
Usage:  python evals/add_feedback_cases.py feedback/reviewer_feedback.csv evals/regression_cases.jsonl"""
import csv
import json
import sys


def convert(src, dst):
    rows = [r for r in csv.DictReader(open(src, encoding="utf-8", newline="")) if r["ai_value"] != r["corrected_value"]]
    with open(dst, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps({"case": r["claim_ref"], "field": r["field"], "expected": r["corrected_value"], "was": r["ai_value"], "why": r["note"], "added": r["date"]}) + "\n")
    return rows


if __name__ == "__main__":
    rows = convert(sys.argv[1], sys.argv[2])
    print(f"{len(rows)} regression cases written to {sys.argv[2]}")
