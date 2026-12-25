"""Evals for the catalogue assistant: answers must match the database; drafts must contain the item's facts and no
unsupported claims; the guardrail must catch a bad draft.   python -m assistant.evals"""
from __future__ import annotations

import sys

from .catalog import connect, items
from .writer import answer, draft, unsupported_claims

QA = [("What does the Oak desk lamp cost?", [5], ["59.00"]), ("Which is the cheapest mug?", [1], ["9.50"]),
      ("Which t-shirts are under 20?", [3], ["19.90"]), ("Which lamps are in stock?", [5, 6], ["25 in stock", "15 in stock"]),
      ("Do you sell sofas?", [], ["catalogue items"]), ("Show cushions under 25", [8], ["22.00"]),
      ("Which mugs cost between 5 and 10?", [1], ["9.50"])]


def run() -> tuple[int, int]:
    data, passed, total = items(connect()), 0, 0
    for q, ids, facts in QA:
        r = answer(q, data)
        ok = r["items"] == ids and all(f in r["answer"] for f in facts)
        print(f"{'PASS' if ok else 'FAIL'}  qa     {q} -> {r['items']}")
        passed += ok; total += 1
    for item in data:
        d = draft(item)
        ok = item["name"] in d and f"{item['price']:.2f}" in d and not unsupported_claims(d, item) and len(d) < 300
        print(f"{'PASS' if ok else 'FAIL'}  draft  item {item['id']} ({len(d)} chars)")
        passed += ok; total += 1
    bad = draft(data[0]) + " Handmade, waterproof and the best mug you will ever own."
    caught = unsupported_claims(bad, data[0])
    ok = caught == ["waterproof", "handmade", "best"]
    print(f"{'PASS' if ok else 'FAIL'}  guard  bad draft caught: {caught}")
    passed += ok; total += 1
    caught = unsupported_claims(draft(data[1]) + " Dishwasher safe.", data[1])          # the navy mug's data doesn't say so
    fine = unsupported_claims(draft(data[0]), data[0])                                 # the white mug's data does
    ok = caught == ["dishwasher safe"] and fine == []
    print(f"{'PASS' if ok else 'FAIL'}  guard  dishwasher safe caught: {caught}")
    passed += ok; total += 1
    print(f"{passed}/{total} passed")
    return passed, total


if __name__ == "__main__":
    p, t = run()
    sys.exit(0 if p == t else 1)
