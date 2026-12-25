"""Run tickets through the workflow with a SQLite checkpointer (checkpoints.db).
python run_tickets.py all                  every ticket in data/tickets.json
python run_tickets.py crash T-105          the technical node keeps failing (3 attempts): the run stops after classify
python run_tickets.py resume T-105         a NEW process continues T-105 from its last checkpoint
python run_tickets.py history T-101        list the checkpoints of a thread
python run_tickets.py replay T-104         time travel: change the category at the classify checkpoint and re-run from there"""
import json
import sys
from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver

import workflow

TICKETS = {t["id"]: t for t in json.loads((Path(__file__).parent / "data" / "tickets.json").read_text())}
DB = str(Path(__file__).parent / "checkpoints.db")


def cfg(tid):
    return {"configurable": {"thread_id": tid}}


def show(out):
    print(f"  steps: {' -> '.join(out.get('steps', []))}")
    if out.get("reply"):
        print(f"  reply: {out['reply']}")


if __name__ == "__main__":
    cmd, tid = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
    with SqliteSaver.from_conn_string(DB) as saver:
        if cmd == "all":
            app = workflow.build(saver)
            for t in TICKETS.values():
                if app.get_state(cfg(t["id"])).values:                 # idempotent batch: never process a ticket twice
                    print(t["id"], "already has a checkpoint: skipped")
                    continue
                print(t["id"], t["text"][:60])
                show(app.invoke(t, cfg(t["id"])))
        elif cmd == "crash":
            workflow.FLAKY["fail_times"] = 3                         # more failures than the 3 attempts of the retry policy
            try:
                workflow.build(saver).invoke(TICKETS[tid], cfg(tid))
            except ConnectionError as e:
                snap = workflow.build(saver).get_state(cfg(tid))
                print(f"  CRASH: {e}")
                print(f"  saved state: category={snap.values['category']} priority={snap.values['priority']} steps={snap.values['steps']}")
                print(f"  next node to run: {snap.next}")
        elif cmd == "resume":
            app = workflow.build(saver)
            print(f"  resuming {tid} at {app.get_state(cfg(tid)).next}")
            show(app.invoke(None, cfg(tid)))                       # None = continue from the checkpoint, do not restart
        elif cmd == "history":
            for snap in workflow.build(saver).get_state_history(cfg(tid)):
                print(f"  step {snap.metadata['step']:>2}  next={snap.next}  steps_so_far={snap.values.get('steps', [])}")
        elif cmd == "replay":
            app = workflow.build(saver)
            after_classify = next(s for s in app.get_state_history(cfg(tid)) if s.next and s.next[0] == "general")
            forked = app.update_state(after_classify.config, {"category": "billing"}, as_node="classify")
            print("  forked from the classify checkpoint with category=billing")
            show(app.invoke(None, forked))
