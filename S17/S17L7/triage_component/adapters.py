"""One tool loop, three wire formats. Each adapter turns the same tools into the provider's format, reads tool calls
from its reply and sends the results back the way that API expects."""
from __future__ import annotations

import json
from dataclasses import dataclass, field

from .tools import TOOL_MODELS, schema


@dataclass
class ToolCall:
    id: str
    name: str
    args: dict


@dataclass
class Turn:
    text: str
    calls: list[ToolCall] = field(default_factory=list)


class OpenAIAdapter:
    name = "openai"

    def __init__(self, client, model: str = "gpt-6.2-sol"):
        self.client, self.model, self.items = client, model, []
        self.tools = [{"type": "function", "name": n, "description": m.__doc__.strip(), "parameters": schema(m), "strict": True} for n, m in TOOL_MODELS.items()]

    def start(self, system: str, user: str):
        self.system, self.items = system, [{"role": "user", "content": user}]

    def send(self) -> Turn:
        r = self.client.responses.create(model=self.model, instructions=self.system, input=self.items, tools=self.tools, reasoning={"effort": "low"})
        self.items += [o.model_dump(exclude_none=True) for o in r.output]          # keep calls (and reasoning) in the history
        calls = [ToolCall(o.call_id, o.name, json.loads(o.arguments)) for o in r.output if o.type == "function_call"]
        return Turn(r.output_text, calls)

    def ask_again(self, text: str):
        self.items.append({"role": "user", "content": text})

    def add_results(self, results: list[tuple[ToolCall, dict, bool]]):
        self.items += [{"type": "function_call_output", "call_id": c.id, "output": json.dumps(res)} for c, res, _ in results]


class AnthropicAdapter:
    name = "anthropic"

    def __init__(self, client, model: str = "claude-haiku-5-5"):
        self.client, self.model = client, model
        self.tools = [{"name": n, "description": m.__doc__.strip(), "input_schema": schema(m), "strict": True} for n, m in TOOL_MODELS.items()]

    def start(self, system: str, user: str):
        self.system, self.messages = system, [{"role": "user", "content": user}]

    def send(self) -> Turn:
        # tool_choice stays "auto": some current Claude models (Sonnet 5.5, Opus 5.5) reject forced tool choice ("any" / "tool")
        r = self.client.messages.create(model=self.model, max_tokens=800, system=self.system, messages=self.messages,
                                        tools=self.tools, tool_choice={"type": "auto"})
        self.messages.append({"role": "assistant", "content": [b.model_dump(exclude_none=True) for b in r.content]})
        calls = [ToolCall(b.id, b.name, b.input) for b in r.content if b.type == "tool_use"]
        return Turn("".join(b.text for b in r.content if b.type == "text"), calls)

    def ask_again(self, text: str):
        self.messages.append({"role": "user", "content": text})

    def add_results(self, results):
        self.messages.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": c.id, "content": json.dumps(res), "is_error": err}
                                                          for c, res, err in results]})


class GeminiAdapter:
    name = "gemini"

    def __init__(self, client, model: str = "gemini-3.5-flash-lite"):
        from google.genai import types
        self.client, self.model, self.types = client, model, types
        self.tools = [types.Tool(function_declarations=[types.FunctionDeclaration(name=n, description=m.__doc__.strip(), parameters_json_schema=schema(m))
                                                        for n, m in TOOL_MODELS.items()])]

    def start(self, system: str, user: str):
        t = self.types
        self.system, self.contents = system, [t.Content(role="user", parts=[t.Part(text=user)])]

    def send(self) -> Turn:
        t = self.types
        r = self.client.models.generate_content(model=self.model, contents=self.contents,
                                                config=t.GenerateContentConfig(system_instruction=self.system, tools=self.tools))
        content = r.candidates[0].content
        self.contents.append(content)
        calls = [ToolCall(p.function_call.id or p.function_call.name, p.function_call.name, dict(p.function_call.args or {}))
                 for p in content.parts if p.function_call]
        text = "".join(p.text for p in content.parts if p.text)
        return Turn(text, calls)

    def ask_again(self, text: str):
        self.contents.append(self.types.Content(role="user", parts=[self.types.Part(text=text)]))

    def add_results(self, results):
        t = self.types
        self.contents.append(t.Content(role="user", parts=[t.Part.from_function_response(name=c.name, response=res) for c, res, _ in results]))
