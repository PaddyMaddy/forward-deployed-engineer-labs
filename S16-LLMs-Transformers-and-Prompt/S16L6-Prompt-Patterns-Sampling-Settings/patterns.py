"""Prompt patterns used in the demo. Each returns (system, user) for the same task: triage one support ticket."""
from __future__ import annotations

TICKET = "Hi, since this morning the VPN drops every few minutes for the whole Denver office and calls keep freezing."
QUEUES = "network, access, hardware, billing, software"


def zero_shot(ticket: str = TICKET):
    return "", f"Which queue should this ticket go to ({QUEUES})?\n\n{ticket}"


def role_and_format(ticket: str = TICKET):
    system = ("You are the triage assistant of the PaddyMaddy service desk. Answer with JSON only: "
              '{"queue": one of [' + QUEUES + '], "priority": 1-4, "reason": "<= 15 words"}.')
    return system, f"<ticket>\n{ticket}\n</ticket>"


def few_shot(ticket: str = TICKET):
    examples = [("Locked out after the MFA reset", '{"queue": "access", "priority": 2, "reason": "user cannot sign in"}'),
                ("Invoice PM-INV-1042 was charged twice", '{"queue": "billing", "priority": 3, "reason": "duplicate charge"}'),
                ("Laptop battery is swelling", '{"queue": "hardware", "priority": 1, "reason": "safety risk"}')]
    system, _ = role_and_format(ticket)
    shots = "\n\n".join(f"<ticket>\n{t}\n</ticket>\n{a}" for t, a in examples)
    return system, f"{shots}\n\n<ticket>\n{ticket}\n</ticket>"


def plan_then_answer(ticket: str = TICKET):
    system, _ = role_and_format(ticket)
    system += " Before the JSON, list at most 3 short facts from the ticket that decide the queue and priority, one per line, starting with '- '."
    return system, f"<ticket>\n{ticket}\n</ticket>"


ALL = {"zero-shot": zero_shot, "role + format": role_and_format, "few-shot": few_shot, "plan then answer": plan_then_answer}
