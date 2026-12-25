"""Microsoft Agent Framework calling the A2A agent with stable packages only (agent-framework-core + a2a-sdk).
ask_inventory is an Agent Framework function tool: give it to any Agent(tools=[ask_inventory]) and the model can
delegate stock questions to the remote A2A agent. Here we invoke the tool directly, so no model key is needed.
python maf_client.py [port]"""
import asyncio
import json
import sys

import httpx
from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import new_text_message
from a2a.types import Role, SendMessageRequest
from agent_framework import tool
from google.protobuf.json_format import MessageToDict

PORT = {"value": 9999}


def tidy(v):
    """protobuf Struct stores every number as a float: show 35.0 as 35."""
    if isinstance(v, dict):
        return {k: tidy(x) for k, x in v.items()}
    return int(v) if isinstance(v, float) and v.is_integer() else v


@tool(name="ask_inventory", description="Ask the PaddyMaddy Inventory Agent (A2A) about stock or reservations.")
async def ask_inventory(question: str) -> str:
    async with httpx.AsyncClient() as hc:
        card = await A2ACardResolver(httpx_client=hc, base_url=f"http://127.0.0.1:{PORT['value']}").get_agent_card()
    client = await create_client(agent=card, client_config=ClientConfig(streaming=False))
    last = None
    async for chunk in client.send_message(SendMessageRequest(message=new_text_message(question, role=Role.ROLE_USER))):
        last = MessageToDict(chunk).get("task")
    await client.close()
    texts = [p.get("text") or json.dumps(tidy(p.get("data"))) for a in last.get("artifacts", []) for p in a["parts"]]
    return f"{last['status']['state']}: " + " | ".join(texts)


async def main(port: int):
    PORT["value"] = port
    result = await ask_inventory.invoke(arguments={"question": "How many MON-27 are available?"})
    print("MAF tool ask_inventory ->", " ".join(getattr(c, "text", "") or str(c) for c in result))


if __name__ == "__main__":
    asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 9999))
