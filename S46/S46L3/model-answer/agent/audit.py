"""Append-only audit trail with a hash chain: every entry includes the hash of the one before it, so an edited or
deleted line breaks verification.

    python -m agent.audit anchor      # save the latest hash to a second file
    python -m agent.audit verify
The chain alone can't see a cut at its end, so verify also compares it with the anchor. Keep the anchor where the
people and programs that write the log can't change it.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def path() -> Path:
    return Path(os.getenv("AUDIT_LOG", ROOT / "out" / "audit.jsonl"))


def anchor_path() -> Path:
    return Path(os.getenv("AUDIT_ANCHOR", path().with_suffix(".anchor.json")))


def _hash(entry: dict) -> str:
    return hashlib.sha256(json.dumps({k: v for k, v in entry.items() if k != "hash"}, sort_keys=True).encode()).hexdigest()


def record(event: str, **data) -> dict:
    p = path()
    p.parent.mkdir(parents=True, exist_ok=True)
    lines = p.read_text(encoding="utf-8").splitlines() if p.exists() else []
    prev = json.loads(lines[-1])["hash"] if lines else "0" * 64
    entry = {"seq": len(lines) + 1, "time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "event": event, **data, "prev_hash": prev}
    entry["hash"] = _hash(entry)
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")
    return entry


def anchor() -> dict:
    last = json.loads(path().read_text(encoding="utf-8").splitlines()[-1])
    a = {"seq": last["seq"], "hash": last["hash"]}
    anchor_path().write_text(json.dumps(a) + "\n", encoding="utf-8")
    return a


def verify(p: Path | None = None) -> tuple[bool, str]:
    p = p or path()
    prev, hashes = "0" * 64, []
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        e = json.loads(line)
        if e["prev_hash"] != prev or e["hash"] != _hash(e) or e["seq"] != i:
            return False, f"chain broken at entry {i}"
        prev = e["hash"]
        hashes.append(prev)
    if anchor_path().exists():
        a = json.loads(anchor_path().read_text(encoding="utf-8"))
        if len(hashes) < a["seq"]:
            return False, f"log cut: {len(hashes)} entries, but the anchor was set at entry {a['seq']}"
        if hashes[a["seq"] - 1] != a["hash"]:
            return False, f"entry {a['seq']} does not match the anchor"
    return True, f"{len(hashes)} entries, chain intact"


if __name__ == "__main__":
    if sys.argv[1:] == ["anchor"]:
        print(f"anchored at entry {anchor()['seq']}")
        sys.exit(0)
    ok, msg = verify()
    print(("OK: " if ok else "TAMPERED: ") + msg)
    sys.exit(0 if ok else 1)
