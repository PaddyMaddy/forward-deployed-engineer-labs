"""ServiceNow Table API client (works with a Personal Developer Instance or the local mock).

PDI:    instance_url = https://devNNNNN.service-now.com   (basic auth with a dedicated integration user)
Local:  instance_url = http://127.0.0.1:8081
"""
from __future__ import annotations

import httpx


class ServiceNowClient:
    def __init__(self, instance_url: str, user: str, password: str, http: httpx.Client | None = None):
        self.base = instance_url.rstrip("/") + "/api/now/table"
        self.http = http or httpx.Client(timeout=20)
        self.auth = (user, password)   # basic auth
        self.headers = {"Accept": "application/json", "Content-Type": "application/json"}

    def _call(self, method: str, path: str, **kw) -> dict:
        r = self.http.request(method, f"{self.base}/{path}", auth=self.auth, headers=self.headers, **kw)
        if r.status_code == 401:
            raise PermissionError("ServiceNow: User Not Authenticated (check SN_USER / SN_PASSWORD)")
        r.raise_for_status()
        return r.json()["result"] if r.content else {}

    def incidents(self, query: str = "active=true^ORDERBYnumber", limit: int = 20,
                  fields: str = "sys_id,number,short_description,priority,state,assignment_group") -> list[dict]:
        return self._call("GET", "incident", params={"sysparm_query": query, "sysparm_limit": limit, "sysparm_fields": fields})

    def find_by_correlation(self, correlation_id: str) -> dict | None:
        rows = self._call("GET", "incident", params={"sysparm_query": f"correlation_id={correlation_id}", "sysparm_limit": 1})
        return rows[0] if rows else None

    def create_incident(self, short_description: str, **fields) -> dict:
        return self._call("POST", "incident", json={"short_description": short_description, **fields})

    def add_work_note(self, sys_id: str, note: str) -> dict:
        return self._call("PATCH", f"incident/{sys_id}", json={"work_notes": note})
