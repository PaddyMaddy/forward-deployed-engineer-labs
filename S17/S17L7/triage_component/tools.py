"""The tools the model may call, defined once with Pydantic. They work against a ServiceNow instance (or the local
mock ServiceNow Table API in mock_servicenow.py when no developer instance is available)."""
from __future__ import annotations

import os
from typing import Callable

import httpx
from pydantic import BaseModel, ConfigDict, Field, ValidationError


class GetIncident(BaseModel):
    """Look up one incident by its number (for example INC0010002)."""
    model_config = ConfigDict(extra="forbid")
    number: str = Field(pattern=r"^INC\d{7}$")


class SearchKnowledge(BaseModel):
    """Search published knowledge articles by words in the title."""
    model_config = ConfigDict(extra="forbid")
    query: str = Field(min_length=2, max_length=80)


class AddWorkNote(BaseModel):
    """Add an internal work note to an incident. Use only after you have read the incident."""
    model_config = ConfigDict(extra="forbid")
    number: str = Field(pattern=r"^INC\d{7}$")
    note: str = Field(min_length=3, max_length=500)


def servicenow() -> httpx.Client:
    """Client for a real instance (https://<instance>.service-now.com) or the local mock (uvicorn mock_servicenow:app --port 9420)."""
    base = os.getenv("SN_INSTANCE_URL", "http://127.0.0.1:9420")
    auth = (os.getenv("SN_USER", "paddy.admin"), os.environ.get("SN_PASSWORD", "change-me-locally"))
    return httpx.Client(base_url=base, auth=auth, timeout=10, headers={"Accept": "application/json"})


def in_process_mock():
    """The mock ServiceNow app called in-process (no server, no port): for tests and the offline demo."""
    from fastapi.testclient import TestClient

    import mock_servicenow
    mock_servicenow.reset()
    client = TestClient(mock_servicenow.app)
    client.auth = ("paddy.admin", "change-me-locally")
    client.headers["Accept"] = "application/json"
    return client


class Toolbox:
    def __init__(self, sn: httpx.Client):
        self.sn = sn
        self.specs: dict[str, tuple[type[BaseModel], Callable]] = {
            "get_incident": (GetIncident, self.get_incident), "search_knowledge": (SearchKnowledge, self.search_knowledge),
            "add_work_note": (AddWorkNote, self.add_work_note)}

    def _find(self, number: str) -> dict | None:
        r = self.sn.get("/api/now/table/incident", params={"sysparm_query": f"number={number}", "sysparm_limit": 1})
        r.raise_for_status()
        rows = r.json()["result"]
        return rows[0] if rows else None

    def get_incident(self, a: GetIncident) -> dict:
        inc = self._find(a.number)
        if not inc:
            return {"error": f"{a.number} not found"}
        return {k: inc[k] for k in ("number", "short_description", "priority", "state", "category", "assignment_group")}

    def search_knowledge(self, a: SearchKnowledge) -> dict:
        r = self.sn.get("/api/now/table/kb_knowledge", params={"sysparm_query": f"short_descriptionLIKE{a.query}^workflow_state=published"})
        r.raise_for_status()
        return {"articles": [{"number": x["number"], "title": x["short_description"], "text": x["text"]} for x in r.json()["result"]]}

    def add_work_note(self, a: AddWorkNote) -> dict:
        inc = self._find(a.number)
        if not inc:
            return {"error": f"{a.number} not found"}
        r = self.sn.patch(f"/api/now/table/incident/{inc['sys_id']}", json={"work_notes": a.note})
        r.raise_for_status()
        return {"ok": True, "number": a.number}

    def run(self, name: str, args: dict) -> tuple[dict, bool]:
        """Validate the model's arguments before touching any system. Returns (result, is_error)."""
        if name not in self.specs:
            return {"error": f"unknown tool {name}"}, True
        model, fn = self.specs[name]
        try:
            return fn(model.model_validate(args)), False
        except ValidationError as e:
            return {"error": "invalid arguments", "details": e.errors(include_url=False, include_context=False)}, True


def schema(model: type[BaseModel]) -> dict:
    s = model.model_json_schema()
    s.pop("title", None)
    s.pop("description", None)
    return s


TOOL_MODELS = {"get_incident": GetIncident, "search_knowledge": SearchKnowledge, "add_work_note": AddWorkNote}
