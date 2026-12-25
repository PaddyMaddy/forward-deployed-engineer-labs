import json
from pathlib import Path

import pytest

from settings import Settings, mask
from spend_guard import BudgetExceeded, SpendGuard

PRICES = json.loads(Path(__file__).with_name("prices.json").read_text())["models"]


FAKE_KEY = "sk" + "-proj-" + "ABCDEFGH" * 2 + "1234"  # built at run time: not a real key


def test_mask_never_shows_the_middle_of_a_key():
    assert mask(FAKE_KEY) == "sk-p...1234"
    assert mask("") == "(not set)"
    s = Settings(FAKE_KEY, "", "", 5)
    assert "ABCDEFGH" not in repr(s)


def test_guard_blocks_before_the_budget_is_crossed(tmp_path):
    g = SpendGuard(PRICES, monthly_budget_usd=0.01, ledger=tmp_path / "ledger.json")
    allowed = 0
    with pytest.raises(BudgetExceeded):
        for _ in range(10):
            g.check("example-small-model", 2_000, 1_000)
            g.record("example-small-model", 2_000, 800)
            allowed += 1
    assert allowed == 3
    assert g.spent() <= 0.01


def test_unknown_model_is_refused(tmp_path):
    g = SpendGuard(PRICES, 1, tmp_path / "l.json")
    with pytest.raises(KeyError):
        g.check("some-new-model", 10, 10)
