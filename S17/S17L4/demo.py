"""Offline run of everything in this lesson: tools against the mock ServiceNow, the same question through the
OpenAI, Anthropic and Gemini adapters (scripted provider APIs), a retry after a 503, a fallback, and key safety."""
import logging
import os
import sys

import anthropic
import httpx2
import openai
from google import genai
from google.genai import types

from adapters import AnthropicAdapter, GeminiAdapter, OpenAIAdapter
from keys import RedactKeys, mask
from loop import run
from resilience import retry, with_fallback
from tools import Toolbox, in_process_mock

sys.path.insert(0, "offline")
import scripted_models as sm  # noqa: E402

QUESTION = "What is the status of INC0010002, and is there a knowledge article that helps?"
logging.basicConfig(level=logging.INFO, format="%(levelname)-7s %(name)s: %(message)s", stream=sys.stdout)
for h in logging.getLogger().handlers:
    h.addFilter(RedactKeys())
for noisy in ("httpx", "httpx2", "openai", "anthropic", "google_genai"):
    logging.getLogger(noisy).setLevel(logging.WARNING)


class Retrying:
    """Wrap an adapter so every model call gets retries with backoff (SDK retries are off: max_retries=0)."""

    def __init__(self, adapter, sleep):
        self.a, self.sleep, self.name = adapter, sleep, adapter.name

    def start(self, *a):
        self.a.start(*a)

    def send(self):
        return retry(self.a.send, sleep=self.sleep)

    def add_results(self, r):
        self.a.add_results(r)


def main():
    tools = Toolbox(in_process_mock())
    fake = "test-" + "k" * 20
    waits = []
    ot, ostate = sm.openai_transport(fail_first=1)
    at, _ = sm.anthropic_transport()
    gt, _ = sm.gemini_transport()
    adapters = [OpenAIAdapter(openai.OpenAI(api_key=fake, max_retries=0, http_client=httpx2.Client(transport=ot))),
                AnthropicAdapter(anthropic.Anthropic(api_key=fake, max_retries=0, http_client=httpx2.Client(transport=at))),
                GeminiAdapter(genai.Client(api_key=fake, http_options=types.HttpOptions(httpx_client=__import__("httpx").Client(transport=gt))))]
    for ad in adapters:
        out = run(Retrying(ad, waits.append), tools, QUESTION)
        print(f"[{out['provider']}] {out['steps']} model calls, tools: {[t['tool'] for t in out['trace']]}")
        print(f"   {out['answer']}")
    print(f"openai retry waits: {[round(w, 2) for w in waits]} (HTTP calls to the scripted API: {ostate['n']})")

    bad, _ = sm.openai_transport(always_fail=True)
    at2, _ = sm.anthropic_transport()
    primary = OpenAIAdapter(openai.OpenAI(api_key=fake, max_retries=0, http_client=httpx2.Client(transport=bad)))
    backup = AnthropicAdapter(anthropic.Anthropic(api_key=fake, max_retries=0, http_client=httpx2.Client(transport=at2)))
    used, out, failures = with_fallback([("openai", lambda: run(primary, tools, QUESTION)), ("anthropic", lambda: run(backup, tools, QUESTION))],
                                        sleep=lambda s: None)
    print(f"fallback: answered by {used} after {failures}")

    os.environ["DEMO_KEY"] = "sk-" + "proj-" + "A1b2C3d4" * 3
    logging.getLogger("keys").info("calling the API with key %s", os.environ["DEMO_KEY"])
    print("masked for display:", mask(os.environ["DEMO_KEY"]))


if __name__ == "__main__":
    main()
