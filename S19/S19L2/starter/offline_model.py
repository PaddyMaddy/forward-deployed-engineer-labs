"""The offline stand-in "LLM" for this lesson: what a real model does with prompts/rewrite.txt and
prompts/multi_query.txt, reduced to a vocabulary table so the exercise runs without an API key.
With LLM_MODEL set (see fake_llm.get_chat_model) a real model answers the same prompts instead."""
import re

from fake_llm import get_chat_model

# user words -> policy words (what the rewrite prompt asks a real model to do)
VOCAB = {
    "work from home": "connect from home VPN", "remote access": "VPN connection", "timing out": "connection timed out",
    "food": "meals", "allowance": "reimbursed per day", "business trip": "traveling",
    "sign off": "approval", "dollar": "USD", "claim": "claims",
    "vacation days": "paid annual leave days", "vacation": "annual leave",
    "computer": "laptop", "get a new one": "refresh request",
    "react": "respond within", "payment system": "revenue system", "is down": "down P1 critical",
    "change my password": "passwords changed schedule", "supplier": "vendor", "paperwork": "submit tax form W-9 documents",
    "business class": "economy class flights", "fly": "flights",
}
AREAS = [("IT", ["VPN", "laptop", "respond", "P1"]), ("Finance", ["meals", "USD", "claims", "flights"]),
         ("HR", ["leave"]), ("Security", ["passwords"]), ("Procurement", ["vendor"])]


def to_policy_words(q: str) -> str:
    out = q.rstrip("?.! ")
    for user, policy in VOCAB.items():
        out = re.sub(re.escape(user), policy, out, flags=re.I)
    return out


def area_query(rewritten: str) -> str:
    for area, keys in AREAS:
        if any(k.lower() in rewritten.lower() for k in keys):
            return f"{area} policy: {rewritten}"
    return rewritten


def rules(messages, tools):
    system, question = messages[0].content, messages[-1].content.split("Question:", 1)[-1].strip()
    if "different search queries" in system:
        return "\n".join([question, to_policy_words(question), area_query(to_policy_words(question))])
    return to_policy_words(question)


def make_llm():
    return get_chat_model(rules)
