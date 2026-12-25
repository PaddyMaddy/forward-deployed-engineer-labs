import asyncio
from agent.graph import build
from agent.hub import Hub

async def main():
    async with Hub() as hub:
        async for update in build(hub).astream({"question": "Is the scanner SN-ACME-0042 still under warranty?"}, stream_mode="updates"):
            print({node: list(values) for node, values in update.items()})
        for i in range(7):
            print(i + 1, await hub.call("get_sales_order", {"order": "5001"}))
        try:
            await hub.call("cancel_order", {"order": "5001"})
        except KeyError as e:
            print(e)

asyncio.run(main())
