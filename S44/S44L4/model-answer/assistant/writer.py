"""Answers catalogue questions and drafts product descriptions.

The Q&A is computed from the catalogue (filters, not free text), so prices and stock are always the database's.
Drafts come from a deterministic writer in the lab; a real model (e.g. Azure OpenAI in the client's tenant) replaces
draft() with the same inputs. Every draft goes through unsupported_claims() before staff see it.
"""
from __future__ import annotations

import re
from decimal import Decimal

RISKY = ["waterproof", "handmade", "eco-friendly", "sustainable", "best", "guarantee", "lifetime", "award", "certified", "organic", "microwave safe",
         "dishwasher safe"]


def answer(question: str, items: list[dict]) -> dict:
    q = question.lower()
    types = {i["type"].lower(): i["type"] for i in items}
    kind = next((types[t] for t in types if t.rstrip("s") in q or (t + "s") in q or t.replace("-", "") in q.replace("-", "")), None)
    pool = [i for i in items if not kind or i["type"] == kind]
    m = re.search(r"under (\d+(?:\.\d+)?)", q)
    if m:
        pool = [i for i in pool if i["price"] < Decimal(m.group(1))]
    between = re.search(r"between (\d+(?:\.\d+)?) and (\d+(?:\.\d+)?)", q)
    if between:
        low, high = sorted(Decimal(x) for x in between.groups())
        pool = [i for i in pool if low <= i["price"] <= high]
    if "in stock" in q:
        pool = [i for i in pool if i["stock"] > 0]
    named = [i for i in items if i["name"].lower() in q]
    if named:
        pool = named
    elif not kind and not m and not between:
        return {"answer": "I can answer questions about catalogue items: prices, types, brands and stock.", "items": []}
    if "cheapest" in q and pool:
        pool = [min(pool, key=lambda i: i["price"])]
    if not pool:
        return {"answer": "No catalogue item matches.", "items": []}
    text = "; ".join(f"{i['name']} ({i['brand']}): {i['price']:.2f}, {i['stock']} in stock" for i in pool)
    return {"answer": text, "items": [i["id"] for i in pool]}


def draft(item: dict) -> str:
    return (f"{item['name']} from {item['brand']}. {item['description']} "
            f"A good choice in our {item['type'].lower()} range at {item['price']:.2f}.")


def unsupported_claims(text: str, item: dict) -> list[str]:
    source = f"{item['name']} {item['description']}".lower()
    return [w for w in RISKY if w in text.lower() and w not in source]
