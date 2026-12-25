from pathlib import Path

from find_candidates import main

DATA = Path(__file__).parent.parent / "data"


def test_ranking_and_decisions():
    c = main(str(DATA / "workarounds.csv"), str(DATA / "themes.yaml"))
    assert c[0]["theme"].startswith("Enterprise API pagination") and c[0]["score"] == 15.7 and c[0]["ids"] == ["W01", "W05", "W06", "W10"]
    decisions = {x["theme"].split(" (")[0].split(" for")[0]: x["decision"] for x in c}
    assert decisions["Unclassified"] == "DISCARD"
    assert [x["decision"] for x in c].count("PRODUCTIZE") == 3


def test_memo_has_every_template_section():
    root = Path(__file__).parent.parent
    sections = [l.split(". ", 1)[1].split(" (")[0] for l in (root / "memo_template.md").read_text().splitlines() if l.startswith("## ")]
    memo = (root / "productization_memo.md").read_text()
    for s in sections:
        assert s.split()[0] in memo, s
