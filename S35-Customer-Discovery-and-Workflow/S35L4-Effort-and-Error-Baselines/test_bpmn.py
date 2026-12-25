"""The shipped .bpmn files are exactly what make_bpmn.py produces from the JSON, and they pass the structural checks."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import check_bpmn  # noqa: E402
import make_bpmn  # noqa: E402


def pairs():
    return [(j, j.with_suffix(".bpmn")) for j in sorted(HERE.glob("**/*.json")) if '"lanes"' in j.read_text(encoding="utf-8")
            and "starter" not in j.parts]


def test_bpmn_files_match_their_json_and_pass_checks():
    found = pairs()
    assert found, "no process JSON found"
    for j, b in found:
        assert b.exists(), f"{b.name} missing: run tools/make_bpmn.py"
        assert make_bpmn.build(json.loads(j.read_text(encoding="utf-8"))) == b.read_text(encoding="utf-8"), f"{b.name} is out of date"
        problems, summary = check_bpmn.check(b)
        assert problems == [], problems
