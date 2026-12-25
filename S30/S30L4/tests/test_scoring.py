import json
from pathlib import Path

import scoring

HERE = Path(__file__).resolve().parents[1]


def scored():
    apps = scoring.load(HERE / "data" / "app_portfolio.csv")
    scoring.score(apps, json.loads((HERE / "config" / "scoring_weights.json").read_text()))
    return {a.app_id: a for a in apps}


def test_strategies():
    s = {k: v.strategy for k, v in scored().items()}
    assert s["APP-01"] == "Refactor" and s["APP-06"] == "Retire" and s["APP-05"] == "Repurchase"
    assert s["APP-03"] == "Replatform" and s["APP-07"] == "Retain" and s["APP-09"] == "Rehost"


def test_support_end_lowers_health():
    a = scored()
    assert a["APP-03"].health == 1.0 and a["APP-04"].health == 1.25


def test_waves_respect_dependencies():
    apps = list(scored().values())
    plan = scoring.waves(apps, 4)
    pos = {i: n for n, w in enumerate(plan) for i in w}
    for a in apps:
        for d in a.depends_on:
            if a.app_id in pos and d in pos:
                assert pos[d] < pos[a.app_id] or pos[d] == pos[a.app_id]
    assert "APP-06" not in pos and "APP-01" not in pos and all(len(w) <= 4 for w in plan)
    assert pos["APP-08"] < pos["APP-04"]


def test_workbook(tmp_path):
    apps = list(scored().values())
    scoring.to_xlsx(apps, scoring.waves(apps, 4), tmp_path / "a.xlsx")
    from openpyxl import load_workbook
    wb = load_workbook(tmp_path / "a.xlsx")
    assert wb.sheetnames == ["Portfolio", "Waves"] and wb["Portfolio"].max_row == 13
