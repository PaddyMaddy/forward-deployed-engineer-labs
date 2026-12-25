import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import value_risk_matrix as m  # noqa: E402


def test_quadrants_and_order():
    items = m.classify(HERE / "analysis" / "use_cases.csv")
    q = {i["id"]: i["quadrant"] for i in items}
    assert [i["id"] for i in items if i["quadrant"] == "quick win"] == ["UC01", "UC05", "UC03", "UC04"]
    assert q["UC02"] == "strategic bet"
    assert q["UC10"] == "avoid for now" and q["UC09"] == "avoid for now"
    assert q["UC07"] == "fill-in" and q["UC08"] == "avoid for now"


def test_matrix_file_is_current():
    items = m.classify(HERE / "analysis" / "use_cases.csv")
    assert m.markdown(items) == (HERE / "analysis" / "value_risk_matrix.md").read_text(encoding="utf-8")


def test_to_be_map_has_all_seven_automation_points():
    import json
    names = [n["name"] for n in json.loads((HERE / "process" / "to_be_intake.json").read_text(encoding="utf-8"))["nodes"]]
    assert sorted(n.split()[0] for n in names if n[:1] == "A" and n[1].isdigit()) == [f"A{i}" for i in range(1, 8)]
