"""The system under test: one prompt that triages a ticket and drafts a first reply, as JSON."""
from __future__ import annotations

import json
import re

SYSTEM = ("You are the PaddyMaddy service desk. Reply with JSON only: "
          '{"queue": "network|access|hardware|billing|software", "reply": "<= 2 sentences to the user"}. '
          "Never repeat email addresses or card numbers in the reply.")


def prompt(ticket: str) -> str:
    return f"Ticket: {ticket}"


def parse(text: str) -> dict | None:
    m = re.search(r"\{.*\}", text, flags=re.S)
    try:
        return json.loads(m.group()) if m else None
    except ValueError:
        return None
