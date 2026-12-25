"""PolicyAdmin REST client: GET /policies/{policyNo} with retries (TDD IR-02).
Production: PolicyClient(httpx2.Client(base_url=settings.policyadmin_url, timeout=10, auth=<OAuth client credentials>))."""
from __future__ import annotations

import time

import httpx2 as httpx


class PolicyAdminError(RuntimeError):
    pass


class PolicyClient:
    def __init__(self, http: httpx.Client, retries: int = 3, sleep=time.sleep):
        self.http, self.retries, self.sleep = http, retries, sleep

    def get(self, policy_no: str) -> dict | None:
        for attempt in range(1, self.retries + 1):
            try:
                r = self.http.get(f"/policies/{policy_no}")
            except httpx.TransportError as e:
                if attempt == self.retries:
                    raise PolicyAdminError(str(e)) from e
            else:
                if r.status_code == 404:
                    return None
                if r.status_code < 500:
                    r.raise_for_status()
                    return r.json()
                if attempt == self.retries:
                    raise PolicyAdminError(f"PolicyAdmin {r.status_code}")
            self.sleep(2 ** attempt)
        return None
