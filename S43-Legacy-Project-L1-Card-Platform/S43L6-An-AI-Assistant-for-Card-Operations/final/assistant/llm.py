"""The model behind the assistant.

FakeLLM is deterministic (rules), so the graph, the tests and the evals run without an API key. To use a real model,
implement the same two methods with your provider's chat model (structured output for route(), a short grounded
answer for write()); keep the same inputs and outputs so the evals still apply.
"""
from __future__ import annotations

import re

WRITE_WORDS = ("refund", "reverse", "waive", "change the rate", "update", "post ", "close the account", "credit back")


class FakeLLM:
    def route(self, question: str) -> dict:
        q = question.lower()
        m = re.search(r"\b(\d{3,11})\b", q)
        acct = int(m.group(1)) if m else None
        if any(w in q for w in WRITE_WORDS):
            intent = "write_request"
        elif acct and any(w in q for w in ("interest", "charged", "charge", "why")):
            intent = "explain_interest"
        elif acct and any(w in q for w in ("balance", "limit", "account")):
            intent = "account_summary"
        elif any(w in q for w in ("rule", "rate", "default", "round", "truncat", "rollback", "restart", "routing", "policy", "how is", "how does")):
            intent = "policy_question"
        else:
            intent = "out_of_scope"
        return {"intent": intent, "acct_id": acct}

    def write(self, intent: str, facts: dict) -> str:
        if intent == "explain_interest":
            p = facts["preview"]
            parts = [f"type {l['type_cd']}/{l['cat_cd']:04d}: {l['balance']} at {l['annual_rate']}% ({l['rate_group']}) -> {l['interest']}"
                     for l in p["lines"]]
            extra = " The DEFAULT rate group was used because the account's group has no rate for that category (BR-2)." \
                if any(l["rate_group"] == "DEFAULT" for l in p["lines"]) else ""
            zero = " A 0% promotional rate applies, so no interest is charged on that balance (BR-3)." \
                if any(l["annual_rate"] == "0.00" for l in p["lines"]) else ""
            return (f"Account {p['acct_id']}: this month's interest is {p['total_interest']}. " + "; ".join(parts) +
                    ". Each line is balance x annual rate / 1200, cut (not rounded) to the cent (BR-1)." + extra + zero)
        if intent == "account_summary":
            a = facts["account"]
            return f"Account {a['acct_id']} (card ending {a['card_last4']}): balance {a['curr_bal']}, credit limit {a['credit_limit']}, rate group {a['group_id']}."
        if intent == "policy_question":
            if not facts["passages"]:
                return "I could not find this in the project documents. Please ask the interest service owner."
            return "From the documents: " + " ".join(p["text"].strip("| ").replace(" | ", "; ") for p in facts["passages"][:2])
        if intent == "write_request":
            return ("I can only read data. Changes to balances, rates or refunds need a ticket to card operations "
                    "(it goes through the normal approval and posting process).")
        return "I can help with card account interest, balances and the interest rules. Please ask about one of those."
