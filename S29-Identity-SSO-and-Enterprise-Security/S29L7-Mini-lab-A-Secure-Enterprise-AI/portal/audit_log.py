"""Tamper-evident audit trail: every line carries the hash of the line before it, so editing or deleting a past
line breaks the chain and verify() finds the first broken line. (Ship the file to WORM storage as well.)"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

GENESIS = "0" * 64


def _hash(prev: str, entry: dict) -> str:
    return hashlib.sha256((prev + json.dumps(entry, sort_keys=True, separators=(",", ":"))).encode()).hexdigest()


class AuditLog:
    def __init__(self, path: Path):
        self.path = path
        self.path.touch(exist_ok=True)

    def _last(self) -> str:
        lines = self.path.read_text(encoding="utf-8").splitlines()
        return json.loads(lines[-1])["hash"] if lines else GENESIS

    def write(self, actor: str, action: str, **details) -> dict:
        prev = self._last()
        entry = {"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "actor": actor, "action": action, **details}
        rec = {**entry, "prev": prev, "hash": _hash(prev, entry)}
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")
        return rec

    def verify(self) -> tuple[bool, int | None]:
        prev = GENESIS
        for n, line in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
            rec = json.loads(line)
            entry = {k: v for k, v in rec.items() if k not in ("prev", "hash")}
            if rec["prev"] != prev or rec["hash"] != _hash(prev, entry):
                return False, n
            prev = rec["hash"]
        return True, None
