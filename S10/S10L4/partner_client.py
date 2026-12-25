"""Client for the partner CRM API: token caching and refresh, cursor pagination, 429 handling, credential reload.

Credentials come from a CredentialStore (here a JSON file; in production AWS Secrets Manager or Azure Key Vault),
read again whenever a token is refused, so a rotated secret is picked up without a restart.
"""
from __future__ import annotations

import email.utils
import json
import os
import random
import time
from collections.abc import Iterator
from pathlib import Path

import httpx


class CredentialStore:
    def __init__(self, path: str | Path = "secrets/partner.json"):
        self.path = Path(path)

    def read(self) -> dict:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def write(self, data: dict) -> None:
        """Atomic replace: readers never see a half-written file."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=1), encoding="utf-8")
        os.replace(tmp, self.path)


def retry_after_seconds(value: str | None, default: float = 1.0) -> float:
    """Retry-After is either delta-seconds or an HTTP-date (RFC 9110, 10.2.3)."""
    if not value:
        return default
    if value.isdigit():
        return float(value)
    return max(0.0, email.utils.parsedate_to_datetime(value).timestamp() - time.time())


class PartnerClient:
    def __init__(self, base_url: str, store: CredentialStore, sleep=time.sleep, max_retries: int = 6):
        self.http = httpx.Client(base_url=base_url, timeout=10)
        self.store, self.sleep, self.max_retries = store, sleep, max_retries
        self._token: str | None = None
        self._exp = 0.0
        self.waits: list[float] = []          # what we slept for (observability and tests)
        self.calls = 0

    def _get_token(self) -> str:
        if self._token and time.time() < self._exp - 30:          # refresh 30 s before expiry
            return self._token
        c = self.store.read()
        r = self.http.post("/oauth/token", data={"grant_type": "client_credentials", "client_id": c["client_id"], "client_secret": c["client_secret"]})
        r.raise_for_status()
        body = r.json()
        self._token, self._exp = body["access_token"], time.time() + body["expires_in"]
        return self._token

    def get(self, path: str, **params) -> httpx.Response:
        refreshed = False
        for attempt in range(1, self.max_retries + 1):
            self.calls += 1
            r = self.http.get(path, params=params, headers={"Authorization": f"Bearer {self._get_token()}"})
            if r.status_code == 401 and not refreshed:            # token expired or secret rotated: re-read credentials once
                self._token, refreshed = None, True
                continue
            if r.status_code == 429 or r.status_code >= 500:
                wait = retry_after_seconds(r.headers.get("Retry-After"), default=min(30, 2 ** attempt)) + random.uniform(0, 0.25)
                self.waits.append(round(wait, 2))
                self.sleep(wait)
                continue
            r.raise_for_status()
            return r
        r.raise_for_status()
        raise RuntimeError(f"gave up after {self.max_retries} attempts")

    def iter_customers(self, limit: int = 10) -> Iterator[dict]:
        cursor = None
        while True:
            params = {"limit": limit} | ({"cursor": cursor} if cursor else {})
            page = self.get("/v2/customers", **params).json()
            yield from page["data"]
            cursor = page["next_cursor"]
            if not cursor:
                return
