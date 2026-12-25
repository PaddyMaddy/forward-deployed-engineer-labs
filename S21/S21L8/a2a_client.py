"""Talk to any A2A agent with the a2a-sdk client: discover its Agent Card, send messages, follow the task.
python a2a_client.py [port]"""
import asyncio
import json
import sys

import httpx
from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import get_message_text, new_text_message
from a2a.types import Role, SendMessageRequest
from google.protobuf.json_format import MessageToDict


def tidy(v):
    """protobuf Struct stores every number as a float: show 9.0 as 9."""
    if isinstance(v, dict):
        return {k: tidy(x) for k, x in v.items()}
    return int(v) if isinstance(v, float) and v.is_integer() else v


def task_of(chunk):
    """The SDK yields protobuf StreamResponse items; return the task (or None) in a readable dict."""
    d = MessageToDict(chunk)
    return d.get("task") or d.get("statusUpdate") or d


async def send(client, text, task=None):
    msg = new_text_message(text, role=Role.ROLE_USER)
    if task:                                                     # continue the same task (multi-turn)
        msg.task_id, msg.context_id = task["id"], task["contextId"]
    last = None
    async for chunk in client.send_message(SendMessageRequest(message=msg)):
        last = task_of(chunk)
    state = last["status"]["state"]
    reply = last["status"].get("message", {}).get("parts", [{}])[0].get("text", "")
    arts = [p.get("data") or p.get("text") for a in last.get("artifacts", []) for p in a["parts"]]
    print(f"> {text}\n  task {last['id'][:8]}  state={state}  agent: {reply}")
    for a in arts:
        print(f"  artifact: {json.dumps(tidy(a))}")
    return last


async def main(port: int):
    base = f"http://127.0.0.1:{port}"
    async with httpx.AsyncClient() as hc:
        card = await A2ACardResolver(httpx_client=hc, base_url=base).get_agent_card()
    c = MessageToDict(card)
    print(f"Agent Card: {c['name']} v{c['version']} - {c['description']}")
    print(f"  interface: {c['supportedInterfaces'][0]['protocolBinding']} {c['supportedInterfaces'][0]['url']}  streaming={c['capabilities'].get('streaming')}")
    print(f"  skills: {', '.join(s['id'] for s in c['skills'])}\n")
    client = await create_client(agent=card, client_config=ClientConfig(streaming=False))
    await send(client, "How many LAP-STD-14 are available?")
    t = await send(client, "Please reserve LAP-STD-14 for REQ-7781")
    if t["status"]["state"] == "TASK_STATE_INPUT_REQUIRED":
        await send(client, "2", task=t)
    await send(client, "Reserve 5 LAP-DEV-16 for REQ-7790")
    await client.close()


if __name__ == "__main__":
    asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 9999))
