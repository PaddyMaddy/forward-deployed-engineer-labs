import subprocess
import sys
from decimal import Decimal as D
from pathlib import Path

import openpyxl

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "model"))
import cost_model as cm  # noqa: E402
import estimate as est  # noqa: E402
import xlsx_eval  # noqa: E402


def model():
    a, raw = cm.load(HERE / "model" / "assumptions.csv")
    d = cm.derived(a)
    rows = cm.monthly(a, d)
    return a, raw, d, rows, cm.summary(a, d, rows)


def test_unit_costs_match_the_hand_calculation():
    a, raw, d, rows, s = model()
    assert d["baseline_per_claim"] == D("9.375")                  # 14 x 36 / 60 + 0.065 x 25 x 36 / 60
    assert d["new_aht_min"] == D("4.00")                          # 0.6 x 2 + 0.4 x 7
    assert d["new_people_per_claim"] == D("2.625")                # 4 x 36 / 60 + 0.015 x 25 x 36 / 60
    assert d["token_usd_per_claim"] == D("0.0068")                # (12000 x 0.10 + 1000 x 0.50 + 0.15 x (12000 x 2 + 1000 x 10)) / 1e6


def test_fees_come_from_the_estimate():
    a, *_ = model()
    e = est.estimate(HERE / "model" / "estimate.csv", HERE / "model" / "day_rates.csv")
    assert a["paddymaddy_fees_usd"] == e["fees_usd"]


def test_steady_state_benefit_and_payback():
    a, raw, d, rows, s = model()
    assert cm.r2(rows[-1]["benefit"]) == D("115425.00")           # 18000 x 0.95 x (9.375 - 2.625)
    assert s["payback_month"] == 12
    assert rows[s["payback_month"] - 2]["cumulative"] < 0 <= rows[s["payback_month"] - 1]["cumulative"]


def test_dollar_format():
    assert cm.usd(D("2167063.4")) == "$2,167,063"
    assert cm.usd(D("-5")) == "-$5"


def test_spreadsheet_formulas_give_the_same_numbers(tmp_path):
    a, raw, d, rows, s = model()
    cm.write_xlsx(a, raw, d, tmp_path / "m.xlsx")
    ev = xlsx_eval.Evaluator(openpyxl.load_workbook(tmp_path / "m.xlsx"))
    for row, key in ((2, "benefit"), (3, "tokens"), (4, "infra"), (5, "support"), (6, "one_time"), (7, "net"), (8, "pv")):
        assert abs(D(str(ev.value("Summary", f"B{row}"))) - s[key]) < D("0.01"), key
    assert abs(D(str(ev.value("Monthly", "I37"))) - rows[-1]["cumulative"]) < D("0.01")


def test_summary_file_is_current(tmp_path):
    r = subprocess.run([sys.executable, "model/cost_model.py", "model/assumptions.csv", str(tmp_path)], cwd=HERE, capture_output=True, text=True, check=True)
    assert (tmp_path / "summary.md").read_text(encoding="utf-8") == (HERE / "out" / "summary.md").read_text(encoding="utf-8")
    assert "Payback" in r.stdout
