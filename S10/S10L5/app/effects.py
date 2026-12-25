"""The side effect: a work note on the ServiceNow incident. Made idempotent with a marker, so a retry after a crash
(effect done, "done" not yet recorded) finds the marker and does not add a second note."""
from __future__ import annotations

import httpx


class Transient(Exception):
    pass


class Permanent(Exception):
    pass


class ServiceNowNotes:
    def __init__(self, base_url: str, user: str, password: str, transport: httpx.BaseTransport | None = None):
        self.http = httpx.Client(base_url=base_url, auth=(user, password), timeout=5,
                                 headers={"Accept": "application/json"}, transport=transport)

    def _call(self, method: str, url: str, **kw) -> dict:
        try:
            r = self.http.request(method, url, **kw)
        except httpx.TransportError as e:
            raise Transient(f"ServiceNow unreachable: {type(e).__name__}") from None
        if r.status_code == 429 or r.status_code >= 500:
            raise Transient(f"ServiceNow {r.status_code}")
        if r.status_code >= 400:
            raise Permanent(f"ServiceNow {r.status_code}: {r.text[:120]}")
        return r.json()["result"]

    def add_note_once(self, number: str, event_id: str, text: str) -> str:
        marker = f"[evt:{event_id}]"
        found = self._call("GET", "/api/now/table/incident", params={"sysparm_query": f"number={number}", "sysparm_fields": "sys_id,work_notes", "sysparm_limit": 1})
        if not found:
            raise Permanent(f"incident {number} not found")
        inc = found[0]
        if marker in (inc.get("work_notes") or ""):
            return f"note already on {number} (skipped)"
        self._call("PATCH", f"/api/now/table/incident/{inc['sys_id']}", json={"work_notes": f"{text} {marker}"})
        return f"note added to {number}"
