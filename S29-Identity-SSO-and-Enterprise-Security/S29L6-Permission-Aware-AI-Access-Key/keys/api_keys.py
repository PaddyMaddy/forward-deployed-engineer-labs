"""API keys for service-to-service calls, done safely: shown once, stored only as a hash, rotated with an overlap
window so callers can switch without downtime, and revocable."""
from __future__ import annotations

import hashlib
import hmac
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

PREFIX = "pmk_"


@dataclass
class KeyRecord:
    key_id: str
    client: str
    digest: str
    status: str                  # active | retiring | revoked
    expires: datetime | None = None


class KeyStore:
    def __init__(self, overlap: timedelta = timedelta(hours=24), now=lambda: datetime.now(timezone.utc)):
        self.records: dict[str, KeyRecord] = {}
        self.overlap, self.now = overlap, now

    @staticmethod
    def _digest(raw: str) -> str:
        return hashlib.sha256(raw.encode()).hexdigest()

    def issue(self, client: str) -> str:
        key_id = secrets.token_hex(4)
        raw = f"{PREFIX}{key_id}_{secrets.token_urlsafe(32)}"
        self.records[key_id] = KeyRecord(key_id, client, self._digest(raw), "active")
        return raw                                                     # the only time the full key exists

    def verify(self, raw: str) -> str | None:
        try:
            key_id = raw[len(PREFIX):].split("_", 1)[0]
        except IndexError:
            return None
        rec = self.records.get(key_id)
        if not rec or not hmac.compare_digest(rec.digest, self._digest(raw)):
            return None
        if rec.status == "active" or (rec.status == "retiring" and rec.expires and self.now() < rec.expires):
            return rec.client
        return None

    def rotate(self, client: str) -> str:
        for rec in self.records.values():
            if rec.client == client and rec.status == "active":
                rec.status, rec.expires = "retiring", self.now() + self.overlap
        return self.issue(client)

    def revoke(self, client: str) -> None:
        for rec in self.records.values():
            if rec.client == client:
                rec.status = "revoked"
