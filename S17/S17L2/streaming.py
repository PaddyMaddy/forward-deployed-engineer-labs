"""Streaming: show text as it is generated (lower perceived latency), and collect the final message for parsing."""
from __future__ import annotations

import sys


def stream_anthropic(prompt: str, client=None, model: str = "claude-haiku-5-5", out=sys.stdout) -> tuple[str, dict]:
    import anthropic
    client = client or anthropic.Anthropic()
    with client.messages.stream(model=model, max_tokens=300, messages=[{"role": "user", "content": prompt}]) as stream:
        for text in stream.text_stream:          # text deltas, in order
            out.write(text)
            out.flush()
        final = stream.get_final_message()
    out.write("\n")
    return "".join(b.text for b in final.content if b.type == "text"), {"input": final.usage.input_tokens, "output": final.usage.output_tokens}


def stream_openai(prompt: str, client=None, model: str = "gpt-6.2-sol", out=sys.stdout) -> str:
    from openai import OpenAI
    client = client or OpenAI()
    with client.responses.stream(model=model, input=prompt, reasoning={"effort": "low"}) as stream:
        for event in stream:
            if event.type == "response.output_text.delta":
                out.write(event.delta)
                out.flush()
        final = stream.get_final_response()
    out.write("\n")
    return final.output_text
