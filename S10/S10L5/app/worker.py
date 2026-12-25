"""Worker: claim one event, apply the idempotent side effect, record the result.

python -m app.worker                 loop forever
python -m app.worker --drain         stop when nothing is ready
CRASH_AFTER_EFFECT=1 python -m app.worker --drain   practice: die after the note, before recording "done"
WORKER_NAME=worker-2 python -m app.worker           name shown in logs and stored on the event
"""
from __future__ import annotations

import argparse
import json
import os
import socket
import time

from .effects import Permanent, ServiceNowNotes, Transient
from .inbox import Inbox


def process(inbox: Inbox, notes: ServiceNowNotes, worker: str, now: float | None = None, crash_after_effect: bool = False, log=print) -> bool:
    row = inbox.claim(worker, now)
    if row is None:
        return False
    event = json.loads(row["body"])
    try:
        number = event["data"]["number"]
        text = f"PaddyMaddy automation: {event['type']} received, triage started"
        result = notes.add_note_once(number, row["webhook_id"], text)
    except Transient as e:
        log(f"[{worker}] {row['webhook_id']} attempt {row['attempts']}: {e} -> {inbox.fail(row['webhook_id'], worker, str(e), now=now)}")
        return True
    except (Permanent, KeyError) as e:
        log(f"[{worker}] {row['webhook_id']} rejected: {e!r} -> {inbox.fail(row['webhook_id'], worker, repr(e), permanent=True, now=now)}")
        return True
    if crash_after_effect:
        raise SystemExit(f"[{worker}] crashed after the side effect of {row['webhook_id']} (practice)")
    inbox.complete(row["webhook_id"], worker, result)
    log(f"[{worker}] {row['webhook_id']} done: {result}")
    return True


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--drain", action="store_true")
    a = ap.parse_args()
    inbox = Inbox(os.getenv("INBOX_DB", "inbox.db"))
    notes = ServiceNowNotes(os.getenv("SN_BASE_URL", "http://127.0.0.1:8081"), os.getenv("SN_USER", "paddy.admin"), os.getenv("SN_PASSWORD", ""))
    worker = os.getenv("WORKER_NAME") or f"{socket.gethostname()}-{os.getpid()}"
    crash = os.getenv("CRASH_AFTER_EFFECT") == "1"
    while True:
        if not process(inbox, notes, worker, crash_after_effect=crash, log=lambda m: print(m, flush=True)):
            if a.drain:
                print(f"[{worker}] nothing ready: {inbox.stats()}", flush=True)
                return
            time.sleep(0.5)


if __name__ == "__main__":
    main()
