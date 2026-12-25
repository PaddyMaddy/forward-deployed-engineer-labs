"""Agentic RAG with MULTIPLE agents: a policy agent and a product agent, each owning its index, each published as an
A2A agent (a2a-sdk), and an orchestrator that routes the question, calls them over A2A and composes the answer.
Here the A2A calls run in process (httpx ASGI transport); set POLICY_AGENT_URL / PRODUCT_AGENT_URL to use real servers."""
from __future__ import annotations

import asyncio
import json
import os
import re

import httpx
from a2a.client import ClientConfig, create_client
from a2a.helpers import get_message_text, new_task_from_user_message, new_text_message, new_text_part
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill, Role, SendMessageRequest, TaskState
from google.protobuf.json_format import MessageToDict
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, SystemMessage
from starlette.applications import Starlette

from fake_llm import get_chat_model
from rag_rules import POLICY_WORDS, PRODUCT_WORDS, rag_rules
from single_agent import search_policies, search_products

COUNT = {"llm_calls": 0, "tokens": 0}


def specialist(name, tool, prompt):
    return create_agent(get_chat_model(rag_rules), [tool], system_prompt=prompt, name=name)


SPECIALISTS = {"policy-agent": specialist("policy_agent", search_policies, "You answer policy questions from the policy index."),
               "product-agent": specialist("product_agent", search_products, "You answer product questions from the product sheets.")}


class RagExecutor(AgentExecutor):
    def __init__(self, agent):
        self.agent = agent

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        task = context.current_task or new_task_from_user_message(context.message)
        if not context.current_task:
            await event_queue.enqueue_event(task)
        up = TaskUpdater(event_queue=event_queue, task_id=task.id, context_id=task.context_id)
        out = await self.agent.ainvoke({"messages": [{"role": "user", "content": get_message_text(context.message)}]})
        ai = [m for m in out["messages"] if m.type == "ai"]
        COUNT["llm_calls"] += len(ai)
        COUNT["tokens"] += sum(m.usage_metadata["total_tokens"] for m in ai)
        await up.add_artifact(parts=[new_text_part(out["messages"][-1].content)], name="answer")
        await up.update_status(state=TaskState.TASK_STATE_COMPLETED)

    async def cancel(self, context, event_queue):
        raise NotImplementedError


def a2a_app(name: str, description: str) -> tuple[Starlette, AgentCard]:
    card = AgentCard(name=name, description=description, version="1.0.0", default_input_modes=["text/plain"],
                     default_output_modes=["text/plain"], capabilities=AgentCapabilities(streaming=False),
                     supported_interfaces=[AgentInterface(protocol_binding="JSONRPC", url=f"http://{name}", protocol_version="1.0")],
                     skills=[AgentSkill(id="answer", name="Answer", description=description, tags=["rag"])])
    handler = DefaultRequestHandler(agent_executor=RagExecutor(SPECIALISTS[name]), task_store=InMemoryTaskStore(), agent_card=card)
    return Starlette(routes=create_agent_card_routes(card) + create_jsonrpc_routes(handler, "/")), card


APPS = {"policy-agent": a2a_app("policy-agent", "PaddyMaddy policies (HR, IT, finance, security)"),
        "product-agent": a2a_app("product-agent", "PaddyMaddy product sheets")}


def route_rules(messages, tools):
    """Offline stand-in for the orchestrator model: pick the agents, or compose their answers."""
    system, user = messages[0].content, messages[-1].content
    if system.startswith("Route"):
        targets = (["product-agent"] if re.search(PRODUCT_WORDS, user, re.I) else []) + \
                  (["policy-agent"] if re.search(POLICY_WORDS, user, re.I) else [])
        return json.dumps(targets or ["policy-agent"])
    return " ".join(json.loads(user)["answers"].values())


orchestrator_llm = get_chat_model(route_rules)


async def call_agent(name: str, question: str) -> str:
    app, card = APPS[name]
    url = os.getenv(f"{name.split('-')[0].upper()}_AGENT_URL")
    hc = httpx.AsyncClient() if url else httpx.AsyncClient(transport=httpx.ASGITransport(app=app))
    async with hc:
        client = await create_client(agent=card, client_config=ClientConfig(streaming=False, httpx_client=hc))
        msg = new_text_message(question, role=Role.ROLE_USER)
        last = None
        async for chunk in client.send_message(SendMessageRequest(message=msg)):
            last = MessageToDict(chunk).get("task")
        return last["artifacts"][0]["parts"][0]["text"]


def llm(system, user):
    out = orchestrator_llm.invoke([SystemMessage(system), HumanMessage(user)])
    COUNT["llm_calls"] += 1
    COUNT["tokens"] += out.usage_metadata["total_tokens"]
    return out.content


async def aask(question: str) -> dict:
    COUNT.update(llm_calls=0, tokens=0)
    targets = json.loads(llm("Route the question to policy-agent and/or product-agent. Reply with a JSON list.", question))
    answers = dict(zip(targets, await asyncio.gather(*(call_agent(t, question) for t in targets))))
    final = llm("Combine the agents' answers into one answer; keep the [source] ids.", json.dumps({"q": question, "answers": answers}))
    return {"answer": final, "agents": targets, **COUNT}


def ask(question: str) -> dict:
    return asyncio.run(aask(question))
