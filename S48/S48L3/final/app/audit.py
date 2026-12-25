"""Append-only, hash-chained audit trail (JSON Lines). Each record carries the hash of the previous one, so any edit,
deletion or reordering inside the file breaks the chain and verify() names the first bad record (a cut at the end needs an anchor outside). Ship the file to WORM storage daily."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

GENESIS = "0" * 64


def _hash(rec: dict) -> str:
    return hashlib.sha256(json.dumps(rec, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


class AuditLog:
    def __init__(self, path: str | Path, clock=lambda: datetime.now(timezone.utc)):
        self.path, self.clock = Path(path), clock
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.touch()

    def _last(self) -> tuple[int, str]:
        last = None
        with self.path.open(encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    last = json.loads(line)
        return (last["seq"], last["hash"]) if last else (0, GENESIS)

    def append(self, event: str, actor: str, invoice: str | int | None = None, **data) -> dict:
        seq, prev = self._last()
        rec = {"seq": seq + 1, "ts": self.clock().isoformat(timespec="seconds"), "event": event, "actor": actor,
               "invoice": invoice, "data": data, "prev": prev}
        rec["hash"] = _hash(rec)
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, sort_keys=True) + "\n")
        return rec

    def records(self) -> list[dict]:
        return [json.loads(x) for x in self.path.read_text(encoding="utf-8").splitlines() if x.strip()]

    def verify(self) -> tuple[bool, int | None]:
        prev = GENESIS
        for i, rec in enumerate(self.records(), 1):
            body = {k: v for k, v in rec.items() if k != "hash"}
            if rec["seq"] != i or rec["prev"] != prev or _hash(body) != rec["hash"]:
                return False, i
            prev = rec["hash"]
        return True, None
