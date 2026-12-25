"""Cost control: estimate the cost of each intake, route between model tiers, and enforce per-tenant monthly budgets."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[1] / "config" / "llm_prices.json"


class BudgetExceeded(Exception):
    pass


def tokens(text: str) -> int:
    return max(1, round(len(text.split()) * 1.3))


def choose_tier(estimate_usd: int, photo_quality: float) -> str:
    """Small model by default; the large multimodal model only where it pays for itself."""
    return "large" if estimate_usd > 5_000 or photo_quality < 0.85 else "small"


class CostTracker:
    def __init__(self, cfg: dict):
        self.cfg, self.spent = cfg, defaultdict(float)

    @classmethod
    def from_config(cls) -> "CostTracker":
        return cls(json.loads(CONFIG.read_text(encoding="utf-8")))

    def price(self, tier: str, tin: int, tout: int) -> float:
        p = self.cfg[tier]
        return (tin * p["input"] + tout * p["output"]) / 1_000_000

    def record_intake(self, tenant: str, result) -> float:
        form = result.claim.model_dump_json()
        quality = min((d.get("quality", 1.0) for d in result.damage), default=1.0)
        vision_tier = choose_tier(result.claim.estimate_usd, quality)
        cost = (self.price("small", tokens(form) + 400, 150)                                   # extraction prompt + answer
                + len(result.damage) * self.price(vision_tier, 1100 + 300, 120)                    # each photo (image tokens + prompt)
                + self.price("small", tokens(result.transcript) + 900, 200)                        # policy check over cited clauses
                + self.cfg["speech_per_minute"] * max(1, len(result.transcript.split()) / 150))     # voice note
        return round(self.charge(tenant, cost), 4)

    def charge(self, tenant: str, cost: float) -> float:
        budget = self.cfg["budgets_usd_per_month"].get(tenant, 0)
        if self.spent[tenant] + cost > budget:
            raise BudgetExceeded(f"{tenant}: monthly AI budget ${budget:,} reached; new claims go to manual intake")
        self.spent[tenant] += cost
        return cost

    def status(self, tenant: str) -> str:
        budget = self.cfg["budgets_usd_per_month"].get(tenant, 0)
        share = self.spent[tenant] / budget if budget else 1
        return "hard-stop" if share >= 1 else "warn" if share >= self.cfg["soft_limit_share"] else "ok"
