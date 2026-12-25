import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from score_rounds import summarise  # noqa: E402


def test_sample_scorecards():
    s = summarise(yaml.safe_load((ROOT / "rounds" / "scorecards.yaml").read_text()))
    assert s["per_round"]["customer"] == 3.75 and s["verdict"] == "HIRE"
    assert s["practice_next"] == ["behavioral.impact", "behavioral.specificity", "coding.communication"]


def test_weak_round_blocks_hire():
    cards = [{"round": n, "scores": {"x": 4, "y": 4}} for n in "abc"] + [{"round": "d", "scores": {"x": 2, "y": 3}}]
    s = summarise(cards)
    assert s["overall"] > 3.5 and s["verdict"] == "LEAN HIRE"       # the average is high enough, one round is below 3
