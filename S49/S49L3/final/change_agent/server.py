"""Serve the change agent over A2A (JSON-RPC binding, A2A protocol 1.0).

uvicorn change_agent.server:app --port 9101     ->  agent card at http://127.0.0.1:9101/.well-known/agent-card.json
"""
from __future__ import annotations

import os

from a2a.server.request_handlers import DefaultRequestHandlerV2
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks.inmemory_task_store import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill
from starlette.applications import Starlette

from change_agent.a2a_executor import AgentFrameworkExecutor
from change_agent.agent import build_agent

URL = os.getenv("CHANGE_AGENT_URL", "http://127.0.0.1:9101/")


def card(url: str = URL) -> AgentCard:
    return AgentCard(
        name="paddymaddy-change-manager", version="1.0.0",
        description="Plans normal changes: finds a maintenance window and raises the change request in ServiceNow.",
        supported_interfaces=[AgentInterface(protocol_binding="JSONRPC", url=url, protocol_version="1.0")],
        capabilities=AgentCapabilities(streaming=False), default_input_modes=["text/plain"], default_output_modes=["text/plain"],
        skills=[AgentSkill(id="plan-normal-change", name="Plan a normal change", tags=["itsm", "change"],
                           description="Given an incident, a configuration item and a remediation, create a change request.",
                           examples=["Change needed for INC0010002. CI: vpn-gw-02. Remediation: restart the VPN gateway service."])])


def build_app(agent=None, url: str = URL) -> Starlette:
    c = card(url)
    handler = DefaultRequestHandlerV2(agent_executor=AgentFrameworkExecutor(agent or build_agent()), task_store=InMemoryTaskStore(), agent_card=c)
    return Starlette(routes=[*create_agent_card_routes(c), *create_jsonrpc_routes(handler, "/")])


app = build_app()
