"""Collect live evidence from the running controls: redaction, retention, legal hold, erasure, audit chain,
and the human-approval rule. Writes evidence/controls_check.json. Usage: python collect_evidence.py
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from app import store  # noqa: E402
from app.redaction import redact  # noqa: E402

NOW = datetime(2026, 11, 30, 2, 15, tzinfo=timezone.utc)


def collect() -> dict:
    db = store.connect()
    a = store.save(db, "acme-sample", "paddy@paddymaddy.com", "call me on +1 555-010-4477", "ok", store.iso(45, NOW))
    b = store.save(db, "acme-sample", "maddy@paddymaddy.com", "keep this", "ok", store.iso(45, NOW), tags="legal_hold")
    stored = db.execute("SELECT question, user_ref FROM conversations WHERE id = ?", (a,)).fetchone()
    purged = store.purge_expired(db, NOW)
    erased = store.delete_user(db, "maddy@paddymaddy.com", "dpo", NOW.isoformat())
    chain_ok, _ = store.verify_chain(db)
    policy = yaml.safe_load((ROOT / "config" / "approval_policy.yaml").read_text(encoding="utf-8"))
    return {"checked_at": NOW.isoformat(),
            "DATA-1": {"pass": "[PHONE]" in stored[0] and stored[1].startswith("u_") and redact("x@y.com")[0] == "[EMAIL]"},
            "DATA-2": {"pass": purged["chat"] == [a] and erased == 0, "purged": purged, "legal_hold_kept": b},
            "DATA-3": {"pass": chain_ok},
            "HUM-1": {"pass": policy["create_refund"]["max_usd_without_approval"] == 100 and policy["create_refund"]["approver_must_differ"]}}


if __name__ == "__main__":
    ev = collect()
    out = ROOT / "evidence" / "controls_check.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(ev, indent=1), encoding="utf-8")
    print(json.dumps({k: v["pass"] if isinstance(v, dict) else v for k, v in ev.items()}, indent=1))
