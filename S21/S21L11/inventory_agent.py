"""PaddyMaddy Inventory Agent served over A2A (a2a-sdk 1.x, protocol 1.0, JSON-RPC binding).
Skills: check stock, reserve stock (asks for the quantity if it is missing: task state INPUT_REQUIRED).
The agent's logic is plain Python (no LLM needed); any framework or LLM agent behind an AgentExecutor works the same way.
Run: python inventory_agent.py [port]     card at http://127.0.0.1:<port>/.well-known/agent-card.json"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import uvicorn
from a2a.helpers import get_message_text, new_data_part, new_task_from_user_message, new_text_message, new_text_part
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentProvider, AgentSkill, TaskState
from starlette.applications import Starlette

STOCK = json.loads((Path(__file__).parent / "data" / "stock.json").read_text())


def card(port: int) -> AgentCard:
    return AgentCard(
        name="PaddyMaddy Inventory Agent",
        description="Checks and reserves IT equipment stock in the PaddyMaddy warehouse (sample data).",
        version="1.0.0",
        provider=AgentProvider(organization="PaddyMaddy", url="https://www.paddymaddy.com"),
        default_input_modes=["text/plain"],
        default_output_modes=["text/plain", "application/json"],
        capabilities=AgentCapabilities(streaming=True),
        supported_interfaces=[AgentInterface(protocol_binding="JSONRPC", url=f"http://127.0.0.1:{port}", protocol_version="1.0")],
        skills=[
            AgentSkill(id="check_stock", name="Check stock", description="Available quantity of a SKU (on hand minus reserved).",
                       tags=["inventory"], examples=["How many LAP-STD-14 are available?"]),
            AgentSkill(id="reserve_stock", name="Reserve stock", description="Reserve units of a SKU for a request; asks for the quantity if missing.",
                       tags=["inventory", "write"], examples=["Reserve 2 LAP-STD-14 for REQ-7781"]),
        ])


class InventoryExecutor(AgentExecutor):
    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        task = context.current_task
        if task is None:
            task = new_task_from_user_message(context.message)
            await event_queue.enqueue_event(task)
        up = TaskUpdater(event_queue=event_queue, task_id=task.id, context_id=task.context_id)
        await up.update_status(state=TaskState.TASK_STATE_WORKING, message=new_text_message("Checking the warehouse..."))
        # the whole conversation of this task: earlier turns + this message
        text = " ".join(get_message_text(m) for m in list(task.history) + [context.message])
        sku = re.search("|".join(map(re.escape, STOCK)), text)
        if not sku or sku.group(0) not in STOCK:
            await up.update_status(state=TaskState.TASK_STATE_FAILED, message=new_text_message(f"Unknown SKU. Known: {', '.join(STOCK)}"))
            return
        s = STOCK[sku.group(0)]
        free = s["on_hand"] - s["reserved"]
        if re.search(r"\breserve\b", text, re.I):
            qty = re.search(r"reserve (\d+)|\b(\d+) units?\b|^\s*(\d+)\s*$", get_message_text(context.message), re.I) or \
                  re.search(r"reserve (\d+)", text, re.I)
            if not qty:
                await up.update_status(state=TaskState.TASK_STATE_INPUT_REQUIRED,
                                       message=new_text_message(f"How many {sku.group(0)} should I reserve? {free} are free."))
                return
            n = int(next(g for g in qty.groups() if g))
            if n > free:
                await up.update_status(state=TaskState.TASK_STATE_REJECTED, message=new_text_message(f"Only {free} {sku.group(0)} are free."))
                return
            s["reserved"] += n
            result = {"sku": sku.group(0), "reserved_now": n, "free_after": free - n}
            await up.add_artifact(parts=[new_data_part(result)], name="reservation")
            await up.update_status(state=TaskState.TASK_STATE_COMPLETED, message=new_text_message(f"Reserved {n} x {s['name']}."))
            return
        await up.add_artifact(parts=[new_data_part({"sku": sku.group(0), "name": s["name"], "available": free}),
                                     new_text_part(f"{free} x {s['name']} available")], name="stock")
        await up.update_status(state=TaskState.TASK_STATE_COMPLETED, message=new_text_message("Done."))

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        raise NotImplementedError("cancel is not supported")


def app(port: int) -> Starlette:
    c = card(port)
    handler = DefaultRequestHandler(agent_executor=InventoryExecutor(), task_store=InMemoryTaskStore(), agent_card=c)
    return Starlette(routes=create_agent_card_routes(c) + create_jsonrpc_routes(handler, "/"))


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 9999
    uvicorn.run(app(port), host="127.0.0.1", port=port, log_level="warning")
