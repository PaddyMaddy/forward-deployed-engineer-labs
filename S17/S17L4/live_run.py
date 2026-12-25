"""Live run: the same loop with the real OpenAI API and your ServiceNow instance (or the local mock on port 9420).

Set OPENAI_API_KEY, SN_INSTANCE_URL, SN_USER and SN_PASSWORD in the environment first (see .env.example).
    python live_run.py INC0010002
"""
import logging
import sys

from openai import OpenAI

from adapters import OpenAIAdapter
from keys import RedactKeys, get_key
from loop import run
from tools import Toolbox, servicenow


def main(number: str) -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)-7s %(name)s: %(message)s", stream=sys.stdout)
    for handler in logging.getLogger().handlers:
        handler.addFilter(RedactKeys())
    for noisy in ("httpx", "httpx2", "openai"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    client = OpenAI(api_key=get_key("OPENAI_API_KEY"), timeout=60)
    question = f"What is the status of {number}, and is there a knowledge article that helps?"
    out = run(OpenAIAdapter(client), Toolbox(servicenow()), question)
    print(f"[{out['provider']}] {out['steps']} model calls, tools: {[t['tool'] for t in out['trace']]}")
    print(out["answer"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "INC0010002")
