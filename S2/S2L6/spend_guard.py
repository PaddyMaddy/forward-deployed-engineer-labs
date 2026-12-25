"""A local spend guard: refuse an LLM call that would push this month's estimated spend over the budget.

The provider's own hard spend limit is the real safety net (OpenAI project/organization hard limits,
Gemini project spend caps in AI Studio, Claude Console workspace spend limits). This guard stops a runaway
loop earlier and tells you why, before a request is even sent.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


class BudgetExceeded(RuntimeError):
    pass


class SpendGuard:
    def __init__(self, prices: dict[str, dict[str, float]], monthly_budget_usd: float, ledger: Path):
        self.prices = prices              # model -> {"input": USD per 1M tokens, "output": USD per 1M tokens}
        self.budget = monthly_budget_usd
        self.ledger = ledger

    @staticmethod
    def _month() -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m")

    def _load(self) -> dict:
        if self.ledger.exists():
            return json.loads(self.ledger.read_text(encoding="utf-8"))
        return {}

    def spent(self) -> float:
        return round(self._load().get(self._month(), 0.0), 6)

    def cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        if model not in self.prices:
            raise KeyError(f"No price for model {model!r}: add it to prices.json before using it")
        p = self.prices[model]
        return input_tokens / 1e6 * p["input"] + output_tokens / 1e6 * p["output"]

    def check(self, model: str, input_tokens: int, max_output_tokens: int) -> float:
        """Call BEFORE the request, with the worst case (max output tokens). Returns the estimate."""
        estimate = self.cost(model, input_tokens, max_output_tokens)
        if self.spent() + estimate > self.budget:
            raise BudgetExceeded(f"Blocked: ${self.spent():.4f} spent + ${estimate:.4f} estimated "
                                 f"> ${self.budget:.2f} budget for {self._month()}")
        return estimate

    def record(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """Call AFTER the response, with the real usage numbers the API returned."""
        actual = self.cost(model, input_tokens, output_tokens)
        data = self._load()
        data[self._month()] = round(data.get(self._month(), 0.0) + actual, 6)
        self.ledger.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return actual


if __name__ == "__main__":
    prices = json.loads(Path("prices.json").read_text(encoding="utf-8"))["models"]
    guard = SpendGuard(prices, monthly_budget_usd=0.01, ledger=Path("usage_ledger.json"))
    for i in range(1, 6):
        try:
            est = guard.check("example-small-model", input_tokens=2_000, max_output_tokens=1_000)
            guard.record("example-small-model", 2_000, 800)
            print(f"call {i}: allowed (estimate ${est:.4f}), month total ${guard.spent():.4f}")
        except BudgetExceeded as e:
            print(f"call {i}: {e}")
