"""A deterministic stand-in for a chat-completions API (NOT a model), with OpenAI-shaped responses.

It answers with the numbered steps of the first knowledge-base article in the prompt, counts tokens roughly
(1.3 x words), sleeps a little to imitate latency, and can fail on purpose (fail_on={call_number: "429" | "500" | "timeout"})
so tracing, metrics, retries and fallbacks can be practised offline. Replace it with openai.OpenAI().chat.completions.
"""
from __future__ import annotations

import re
import time
import zlib


class FakeAPIError(Exception):
    def __init__(self, kind: str):
        self.kind = kind
        self.status = {"429": 429, "500": 500, "timeout": None}[kind]
        super().__init__(f"provider error: {kind}")


def count_tokens(text: str) -> int:
    return max(1, round(len(text.split()) * 1.3))


class FakeChatModel:
    def __init__(self, provider: str = "openai", base_ms: int = 20, fail_on: dict[int, str] | None = None):
        self.provider, self.base_ms, self.fail_on, self.calls = provider, base_ms, fail_on or {}, 0

    def create(self, *, model: str, messages: list[dict], max_tokens: int = 300, temperature: float = 0) -> dict:
        self.calls += 1
        if self.calls in self.fail_on:
            kind = self.fail_on[self.calls]
            time.sleep((self.base_ms * 5 if kind == "timeout" else 5) / 1000)
            raise FakeAPIError(kind)
        prompt = "\n".join(m["content"] for m in messages)
        steps = re.findall(r"(?m)^\d\. .+$", prompt)
        text = "\n".join(steps[:4]) if steps else "I don't have an article for that. Please raise a ticket in the portal."
        jitter = zlib.crc32(prompt.encode()) % 15                     # deterministic per prompt
        time.sleep((self.base_ms + jitter + len(text) // 40) / 1000)
        p, c = count_tokens(prompt), min(max_tokens, count_tokens(text))
        return {"id": f"chatcmpl-{self.calls:05d}", "model": model, "object": "chat.completion",
                "choices": [{"index": 0, "message": {"role": "assistant", "content": text}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": p, "completion_tokens": c, "total_tokens": p + c}}
