import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import discovery_check  # noqa: E402


def test_discovery_artefacts_are_consistent(tmp_path):
    shutil.copytree(HERE / "analysis", tmp_path / "a")
    problems, grid, tacit, counts = discovery_check.run(tmp_path / "a")
    assert problems == []
    assert counts == (10, 16, 14)
    assert grid["manage closely"] == ["Jordan Lee (sample)", "Alex Rivera (sample)"]
    assert len(tacit) == 7
    assert (tmp_path / "a" / "glossary.md").read_text(encoding="utf-8") == (HERE / "analysis" / "glossary.md").read_text(encoding="utf-8")


def test_an_unknown_noun_and_an_orphan_noun_are_reported(tmp_path):
    shutil.copytree(HERE / "analysis", tmp_path / "a")
    v = tmp_path / "a" / "verbs.csv"
    v.write_text(v.read_text(encoding="utf-8").replace("Claim number; Intake register", "Claim number; Intake log"), encoding="utf-8")
    problems, *_ = discovery_check.run(tmp_path / "a")
    assert "verb 'record': noun 'Intake log' is not in nouns.csv" in problems
    assert "noun Intake register: no verb uses it (ask what happens to it)" in problems


def test_starter_templates_have_the_right_columns():
    for name, first in (("stakeholders.csv", "name,role"), ("nouns.csv", "noun,definition"), ("verbs.csv", "verb,actor")):
        assert (HERE / "starter" / "analysis" / name).read_text(encoding="utf-8").startswith(first)
