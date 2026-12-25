"""python run_assistant.py ["request"] [--deny]      (add LangSmith env vars to trace the run, see COMMANDS.md)"""
import asyncio
import logging
import sys

from langgraph.types import Command

from assistant import build

logging.getLogger("httpx").setLevel(logging.WARNING)      # keep the output readable
REQUEST = "We need 4 developer laptops for the new platform team (REQ-8120). Check stock and raise a PO if needed."


async def main(request: str, approve: bool):
    app, cfg = build(), {"configurable": {"thread_id": "REQ-8120"}}
    state = await app.ainvoke({"request": request}, cfg)
    if "__interrupt__" in state:
        p = state["__interrupt__"][0].value
        print(f"APPROVAL NEEDED: {p['action']} {p['quote']['quantity']} x {p['quote']['sku']} = USD {p['quote']['total_usd']:,} "
              f"(IT budget left USD {p['budget_left']:,}) -> {'approved' if approve else 'denied'} by Maddy")
        state = await app.ainvoke(Command(resume={"approve": approve, "by": "Maddy"}), cfg)
    for line in state["log"]:
        print("  " + line)
    print("ANSWER:", state["answer"])
    return state


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    asyncio.run(main(args[0] if args else REQUEST, "--deny" not in sys.argv))
