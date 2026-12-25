import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import check_pack  # noqa: E402


def test_reference_pack_is_complete():
    assert check_pack.check(HERE / "final" / "pack") == []


def test_starter_pack_lists_the_work_to_do():
    gaps = check_pack.check(HERE / "starter" / "pack")
    assert "HLD: NFR-01: target has no number ('empty')" in gaps
    assert "LLD: 0 failure rows (need at least 5)" in gaps
    assert "OpenAPI: only 0 operations (need ask, clause, feedback, re-index)" in gaps
    assert any(g.startswith("ADR:") for g in gaps)


def test_removing_a_verification_method_is_caught(tmp_path):
    shutil.copytree(HERE / "final" / "pack", tmp_path / "p")
    hld = tmp_path / "p" / "HLD.md"
    hld.write_text(hld.read_text(encoding="utf-8").replace("| Index job report |", "| |"), encoding="utf-8")
    assert "HLD: NFR-07: no verification method" in check_pack.check(tmp_path / "p")
