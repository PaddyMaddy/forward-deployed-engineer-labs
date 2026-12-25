"""A scripted stand-in for an LLM so the whole flow can be run and tested offline. Each reply is what real models
sometimes return: clean JSON, JSON in a code fence, a wrong value, chatter."""
from __future__ import annotations


class ScriptedLLM:
    def __init__(self, replies: list[str]):
        self.replies, self.prompts = list(replies), []

    def __call__(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return self.replies.pop(0)
