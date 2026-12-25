"""A small ServiceNow Table API client with retries: the code under test in this lesson."""
from __future__ import annotations

import time

import httpx


class ServiceNowError(RuntimeError):
    pass


class ServiceNowClient:
    def __init__(self, base_url: str, user: str, password: str, transport: httpx.BaseTransport | None = None,
                 retries: int = 3, backoff: float = 0.5, sleep=time.sleep):
        self.http = httpx.Client(base_url=base_url.rstrip("/"), auth=(user, password), timeout=10,
                                 headers={"Accept": "application/json"}, transport=transport)
        self.retries, self.backoff, self.sleep = retries, backoff, sleep

    def _request(self, method: str, url: str, **kw) -> httpx.Response:
        for attempt in range(1, self.retries + 1):
            try:
                r = self.http.request(method, url, **kw)
            except httpx.TransportError:
                if attempt == self.retries:
                    raise
            else:
                if r.status_code not in (429, 502, 503, 504):
                    break
                if attempt == self.retries:
                    break
            self.sleep(self.backoff * 2 ** (attempt - 1))       # 0.5, 1, 2 ... seconds
        if r.status_code >= 400:
            raise ServiceNowError(f"{method} {url} -> {r.status_code}: {r.json().get('error', {}).get('message', r.text)}")
        return r

    def open_incidents(self, priority: str | None = None, limit: int = 20) -> list[dict]:
        q = "state!=6^state!=7" + (f"^priority={priority}" if priority else "") + "^ORDERBYnumber"
        r = self._request("GET", "/api/now/table/incident",
                          params={"sysparm_query": q, "sysparm_limit": limit, "sysparm_fields": "sys_id,number,short_description,priority,state"})
        return r.json()["result"]

    def create_incident(self, short_description: str, caller: str, priority: str = "4") -> dict:
        r = self._request("POST", "/api/now/table/incident", json={"short_description": short_description, "caller_id": caller, "priority": priority})
        return r.json()["result"]

    def add_work_note(self, sys_id: str, note: str) -> dict:
        return self._request("PATCH", f"/api/now/table/incident/{sys_id}", json={"work_notes": note}).json()["result"]
