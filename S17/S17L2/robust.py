"""When the model is NOT constrained by a schema feature (older models, Ollama, a free-text reply), parse defensively:
extract JSON, validate it, and on failure ask once more with the exact validation error."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Callable

from pydantic import BaseModel, ValidationError

FENCE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.S)


def extract_json(text: str) -> str:
    """Accept bare JSON, JSON in a ```json fence, or JSON after some chatter; return the JSON text."""
    m = FENCE.search(text)
    if m:
        return m.group(1)
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end < start:
        raise ValueError("no JSON object in the reply")
    return text[start:end + 1]


@dataclass
class Outcome:
    value: BaseModel | None
    attempts: int
    errors: list[str] = field(default_factory=list)


def parse_with_repair(ask: Callable[[str], str], prompt: str, schema: type[BaseModel], max_attempts: int = 2) -> Outcome:
    """ask(prompt) -> reply text. On a parse or validation error, send one repair prompt that quotes the error."""
    errors: list[str] = []
    current = prompt
    for attempt in range(1, max_attempts + 1):
        reply = ask(current)
        try:
            return Outcome(schema.model_validate_json(extract_json(reply)), attempt, errors)
        except (ValueError, ValidationError) as e:
            msg = e.errors(include_url=False) if isinstance(e, ValidationError) else str(e)
            errors.append(json.dumps(msg, default=str) if not isinstance(msg, str) else msg)
            current = (f"{prompt}\n\nYour previous reply was not valid. Error: {errors[-1]}\n"
                       f"Reply again with ONLY a JSON object that matches this schema:\n{json.dumps(schema.model_json_schema())}")
    return Outcome(None, max_attempts, errors)
