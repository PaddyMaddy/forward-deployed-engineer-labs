"""Walk through the data-protection controls end to end on a sample database.
Usage: python demo.py   (writes copilot.db and copilot-app-sample.txt in this folder)
"""
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from app import log_filter, store  # noqa: E402

NOW = datetime(2026, 11, 30, 2, 15, tzinfo=timezone.utc)


def main(db_path: str = "copilot.db", log_path: str = "copilot-app-sample.txt") -> None:
    Path(db_path).unlink(missing_ok=True)
    db = store.connect(db_path)
    log = log_filter.setup(log_path)
    samples = [("paddy@paddymaddy.com", "VPN drops, call me on +1 555-010-4477", "1. Refresh the connection.", 45, "chat", ""),
               ("maddy@paddymaddy.com", "My password is Winter-2026! please reset it", "I can't reset passwords in chat.", 40, "chat", ""),
               ("paddy@paddymaddy.com", "Mailbox full", "1. Empty Deleted Items.", 10, "chat", ""),
               ("it-lead@acme.example.com", "Payroll export failed for acme (sample)", "Raised ticket T-1002.", 200, "ticket_link", ""),
               ("maddy@paddymaddy.com", "Laptop spill, card 4111 1111 1111 1111 on file?", "1. Unplug it now.", 50, "chat", "legal_hold"),
               ("paddy@paddymaddy.com", "Teams offline", "1. Reset your status.", 2, "chat", "")]
    for email, q, a, days, cls, tags in samples:
        cid = store.save(db, "paddymaddy" if "paddymaddy" in email else "acme-sample", email, q, a, store.iso(days, NOW), cls, tags)
        log.info("stored conversation %s for %s: %s", cid, email, q)
    print("== stored rows (redacted, pseudonymized)")
    for row in db.execute("SELECT id, user_ref, retention_class, tags, question FROM conversations"):
        print("  ", row)
    print("== log file (PII filtered before writing)")
    print("  ", Path(log_path).read_text(encoding="utf-8").splitlines()[1].split(" pm.copilot ")[1])
    print("== retention dry run:", {k: v for k, v in store.purge_expired(db, NOW, dry_run=True).items()})
    print("== retention purge:  ", store.purge_expired(db, NOW))
    print("== erasure request for paddy@paddymaddy.com: deleted", store.delete_user(db, "paddy@paddymaddy.com", "dpo:maddy", NOW.isoformat()))
    print("== remaining rows:", [r[0] for r in db.execute("SELECT id FROM conversations")])
    db.commit()
    print("== audit chain valid:", store.verify_chain(db))
    try:
        db.execute("UPDATE audit_log SET actor = 'someone-else' WHERE id = 2")
    except sqlite3.DatabaseError as e:
        print("== update through the app connection refused:", e)
    db.close()
    raw = sqlite3.connect(db_path)                                  # an attacker with file access drops the trigger
    raw.execute("DROP TRIGGER audit_no_update")
    raw.execute("UPDATE audit_log SET details = '{\"deleted\": 0}' WHERE action = 'dsr.erasure'")
    raw.commit()
    print("== after tampering with the file, audit chain valid:", store.verify_chain(store.connect(db_path)))


if __name__ == "__main__":
    main()
