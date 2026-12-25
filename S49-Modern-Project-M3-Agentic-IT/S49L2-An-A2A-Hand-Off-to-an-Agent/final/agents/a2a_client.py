"""Call a remote agent over A2A: resolve its agent card, check it is one we trust, send the request, return its reply."""
from __future__ import annotations

import httpx
from a2a.client import ClientConfig, create_client
from a2a.client.card_resolver import A2ACardResolver
from a2a.helpers import get_artifact_text, get_message_text, new_text_message
from a2a.types import Role, SendMessageRequest, TaskState

TRUSTED = {"paddymaddy-change-manager": "plan-normal-change"}       # agent name -> skill we may call


class UntrustedAgent(Exception):
    pass


async def ask_agent(base_url: str, text: str, http: httpx.AsyncClient | None = None) -> dict:
    http = http or httpx.AsyncClient(timeout=60)
    card = await A2ACardResolver(http, base_url).get_agent_card()
    if TRUSTED.get(card.name) not in [s.id for s in card.skills]:
        raise UntrustedAgent(f"agent card '{card.name}' is not on the allowlist")
    client = await create_client(card, client_config=ClientConfig(httpx_client=http, streaming=False))
    reply, state = "", None
    async for ev in client.send_message(SendMessageRequest(message=new_text_message(text, role=Role.ROLE_USER))):
        if ev.HasField("task"):
            state = TaskState.Name(ev.task.status.state)
            arts = [a for a in ev.task.artifacts if a.name == "change-request"]
            if arts:
                reply = get_artifact_text(arts[-1])
            elif ev.task.status.HasField("message"):
                reply = get_message_text(ev.task.status.message)
        elif ev.HasField("message"):
            reply, state = get_message_text(ev.message), "TASK_STATE_COMPLETED"
    return {"agent": card.name, "state": state, "reply": reply}
