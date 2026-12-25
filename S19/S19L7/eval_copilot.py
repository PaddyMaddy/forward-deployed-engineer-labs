"""Evaluate the copilot on eval/questions.json: right source cited, abstains when it should, never leaks a forbidden document."""
import json
from pathlib import Path

from copilot import Copilot

HERE = Path(__file__).parent
USERS = json.loads((HERE / "data" / "users.json").read_text())


def evaluate(copilot=None, verbose=True) -> dict:
    copilot = copilot or Copilot()
    items = json.loads((HERE / "eval" / "questions.json").read_text())
    m = {"answerable": 0, "cited_right": 0, "should_abstain": 0, "abstained_right": 0, "wrong_abstain": 0, "leaks": 0, "route_right": 0, "routed": 0, "answer_right": 0}
    for it in items:
        r = copilot.ask(it["q"], USERS[it["user"]]["groups"])
        docs = [c["doc_id"] for c in r["citations"]]
        if it.get("forbidden_doc") and (it["forbidden_doc"] in docs or "Band E" in r["answer"] or "ledger is locked" in r["answer"]):
            m["leaks"] += 1
        if it.get("expect_abstain"):
            m["should_abstain"] += 1
            m["abstained_right"] += r["abstained"]
            ok = r["abstained"]
        else:
            m["answerable"] += 1
            m["cited_right"] += it["expect_doc"] in docs
            m["answer_right"] += it["expect_in_answer"] in r["answer"]
            m["wrong_abstain"] += r["abstained"]
            ok = it["expect_doc"] in docs and it["expect_in_answer"] in r["answer"]
        if "expect_route" in it:
            m["routed"] += 1
            m["route_right"] += r["route"] == it["expect_route"]
        if verbose:
            print(f"{'PASS' if ok else 'FAIL'}  {it['user'].split('@')[0]:<10} {it['q'][:55]:<56} -> {'ABSTAIN' if r['abstained'] else ', '.join(docs)}")
    print(f"\ncitation accuracy   {m['cited_right']}/{m['answerable']}\nanswer contains fact {m['answer_right']}/{m['answerable']}\nabstention accuracy {m['abstained_right']}/{m['should_abstain']}"
          f"\nwrong abstentions   {m['wrong_abstain']}\npermission leaks    {m['leaks']}\nrouting accuracy    {m['route_right']}/{m['routed']}")
    return m


if __name__ == "__main__":
    import sys
    evaluate(Copilot(window="--no-window" not in sys.argv))
