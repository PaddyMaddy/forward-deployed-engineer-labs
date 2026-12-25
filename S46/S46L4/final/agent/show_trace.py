"""Ask one question and print its trace as a tree (local mode) or its Langfuse trace id.

    python -m agent.show_trace "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?" --approve Maddy
"""
import argparse
import asyncio

from . import tracing
from .graph import ask

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("question", nargs="+")
    ap.add_argument("--approve", help="approver name: approve any write")
    a = ap.parse_args()
    decide = (lambda p: {"approved": True, "by": a.approve}) if a.approve else None
    s = asyncio.run(ask(" ".join(a.question), decide))
    print(s["answer"])
    print(f"trace {s['trace_id']} ({tracing.mode()} mode)")
    if tracing.mode() == "local":
        print(tracing.tree(s["trace_id"]))
