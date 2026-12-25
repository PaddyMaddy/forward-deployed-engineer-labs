"""Ask the agent a question in the terminal; any write waits for your approval.

    ALLOW_WRITES=true python -m agent.approve_cli "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?"
    ... --approver Maddy --no --comment "Duplicate of INC0010001"    (a rejection needs a comment)
    ... --approver Maddy --yes    (approve without the prompt, for scripted demos)
"""
import argparse
import asyncio
import json

from .graph import ask


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("question", nargs="+")
    ap.add_argument("--approver", default="Maddy")
    ap.add_argument("--yes", action="store_true")
    ap.add_argument("--no", action="store_true")
    ap.add_argument("--comment", default="", help="kept in the decision entry; required when you reject")
    a = ap.parse_args()
    if a.no and not a.comment.strip():
        ap.error("--no needs --comment: say why")

    def decide(pending: dict) -> dict:
        print(f"APPROVAL NEEDED: {pending['tool']}\n{json.dumps(pending['args'], indent=1)}")
        ok = True if a.yes else False if a.no else input("approve? [y/N] ").strip().lower() == "y"
        comment = a.comment.strip()
        while not ok and not comment:
            comment = input("why not? ").strip()
        print(f"-> {'approved' if ok else 'rejected'} by {a.approver}")
        return {"approved": ok, "by": a.approver, "comment": comment}

    s = asyncio.run(ask(" ".join(a.question), decide))
    for o in s.get("observations", []):
        print(f"  tool {o['tool']}({', '.join(f'{k}={v}' for k, v in o['args'].items())})")
    print(s["answer"])


if __name__ == "__main__":
    main()
