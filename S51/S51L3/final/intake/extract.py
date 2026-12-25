"""Field extraction from the claim form (rule-based lab extractor; production: an LLM with structured output, same schema)."""
from __future__ import annotations

import re

from .models import ClaimFacts

FIELDS = {"policy_no": "Policy number", "vehicle": "Vehicle", "loss_date": "Date of loss", "place": "Place",
          "description": "What happened", "estimate_usd": "Repair estimate (USD)", "driver": "Driver"}


def extract(form_text: str) -> ClaimFacts:
    got = {}
    for key, label in FIELDS.items():
        m = re.search(rf"^{re.escape(label)}:\s*(.+)$", form_text, re.M)
        if m:
            got[key] = m.group(1).strip()
    return ClaimFacts(**got)
