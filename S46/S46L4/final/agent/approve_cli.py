"""Ask the agent a question in the terminal; any write waits for your approval.

    ALLOW_WRITES=true python -m agent.approve_cli "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?"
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
    a = ap.parse_args()

    def decide(pending: dict) -> dict:
        print(f"APPROVAL NEEDED: {pending['tool']}\n{json.dumps(pending['args'], indent=1)}")
        ok = True if a.yes else False if a.no else input("approve? [y/N] ").strip().lower() == "y"
        print(f"-> {'approved' if ok else 'rejected'} by {a.approver}")
        return {"approved": ok, "by": a.approver}

    s = asyncio.run(ask(" ".join(a.question), decide))
    for o in s.get("observations", []):
        print(f"  tool {o['tool']}({', '.join(f'{k}={v}' for k, v in o['args'].items())})")
    print(s["answer"])


if __name__ == "__main__":
    main()
