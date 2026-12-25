"""Keep evals alive: turn thumbs-down feedback into new golden-case candidates for a human to finish.

New questions (not yet in the golden set) with negative ratings become draft cases with empty must_include; a reviewer
fills the expected facts from the KB (or writes a new KB article) before the case joins data/golden.jsonl.
Usage: python evals/harvest.py
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def harvest() -> list[dict]:
    known = {json.loads(l)["input"].lower() for l in (ROOT / "data" / "golden.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
    fb = [json.loads(l) for l in (ROOT / "data" / "feedback.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    down = Counter(f["question"] for f in fb if f["rating"] == "down" and f["question"].lower() not in known)
    drafts = []
    for i, (q, n) in enumerate(down.most_common(), 1):
        comments = [f["comment"] for f in fb if f["question"] == q and f["comment"]]
        drafts.append({"id": f"NEW{i:02d}", "category": "todo", "tags": ["from_feedback"], "input": q, "must_include": [],
                       "must_not_include": [], "reference": "TODO: reviewer writes the expected answer", "source": "feedback",
                       "times_reported": n, "user_comments": comments})
    return drafts


if __name__ == "__main__":
    drafts = harvest()
    out = ROOT / "data" / "golden_candidates.jsonl"
    out.write_text("".join(json.dumps(d) + "\n" for d in drafts), encoding="utf-8")
    for d in drafts:
        print(f"{d['id']}  reported {d['times_reported']}x  {d['input']}  comments: {d['user_comments']}")
    print(f"{len(drafts)} draft cases -> {out.relative_to(ROOT)} (review them before adding to golden.jsonl)")
