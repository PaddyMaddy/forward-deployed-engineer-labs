"""Token streaming. The lab model streams the extractive answer word by word; a real model streams its tokens the same way
(OpenAI / Azure OpenAI 'stream': true). The API turns the stream into Server-Sent Events."""
from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator


async def stream_words(text: str, delay: float = 0.0) -> AsyncIterator[str]:
    words = text.split(" ")
    for i, w in enumerate(words):
        yield w + (" " if i < len(words) - 1 else "")
        await asyncio.sleep(delay)


def sse(event: str, data) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"
