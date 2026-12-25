import json
from pathlib import Path

HERE = Path(__file__).parent


def test_as_is_minutes_in_the_map_match_the_baseline():
    names = {n["id"]: n["name"] for n in json.loads((HERE / "process" / "as_is_intake.json").read_text(encoding="utf-8"))["nodes"]}
    report = (HERE / "baseline_report.md").read_text(encoding="utf-8")
    assert "(5.5 min)" in names["Task_Key"] and "Step: keying | 5.50 min" in report
    assert "(1.6 min)" in names["Task_Policy"] and "Step: policy lookup | 1.59 min" in report
