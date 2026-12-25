import shutil
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import check_lld  # noqa: E402


def test_lld_artefacts_are_consistent():
    problems, notes = check_lld.check(HERE)
    assert problems == []
    assert notes == ["OpenAPI 3.2.0 valid", "6 tables load in SQLite", "9 claim states agree",
                     "8/8 operations appear in sequences", "2 agents read-only with limits"]


def test_a_new_status_in_only_one_place_is_caught(tmp_path):
    shutil.copytree(HERE, tmp_path / "c", ignore=shutil.ignore_patterns("__pycache__"))
    p = tmp_path / "c" / "api" / "claimpilot-openapi.yaml"
    p.write_text(p.read_text(encoding="utf-8").replace("deficient, rejected, failed]", "deficient, rejected, failed, on_hold]"), encoding="utf-8")
    problems, _ = check_lld.check(tmp_path / "c")
    assert any("status mismatch: db CHECK" in x and "on_hold" in x for x in problems)


def test_giving_the_extraction_agent_a_write_tool_is_caught(tmp_path):
    shutil.copytree(HERE, tmp_path / "c", ignore=shutil.ignore_patterns("__pycache__"))
    p = tmp_path / "c" / "config" / "agent_policy.yaml"
    pol = yaml.safe_load(p.read_text(encoding="utf-8"))
    pol["agents"]["extraction_agent"]["tools"] = [{"name": "register_in_coreclaims", "access": "write"}]
    p.write_text(yaml.safe_dump(pol), encoding="utf-8")
    problems, _ = check_lld.check(tmp_path / "c")
    assert "agent extraction_agent: tool register_in_coreclaims is not read-only" in problems


def test_an_invalid_openapi_change_is_caught(tmp_path):
    shutil.copytree(HERE, tmp_path / "c", ignore=shutil.ignore_patterns("__pycache__"))
    p = tmp_path / "c" / "api" / "claimpilot-openapi.yaml"
    p.write_text(p.read_text(encoding="utf-8").replace("        - name: taskId\n          in: path\n          required: true",
                                                       "        - name: taskId\n          in: path\n          required: false", 1), encoding="utf-8")
    problems, _ = check_lld.check(tmp_path / "c")
    assert problems and problems[0].startswith("OpenAPI invalid")
