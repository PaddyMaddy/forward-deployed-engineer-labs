"""Adds a change_request table to the shared mock ServiceNow (the base mock covers incident, sys_user, kb_knowledge)."""
from servicenow import mock_servicenow as base

app = base.app


def reset() -> None:
    base.reset()
    base.DB["change_request"] = {}


reset()
