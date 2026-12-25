import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check_pack  # noqa: E402


def test_pack_is_complete():
    assert check_pack.check() == []


def test_checker_catches_gaps(tmp_path, monkeypatch):
    import shutil
    shutil.copytree(check_pack.DOCS, tmp_path / "docs")
    tdd = tmp_path / "docs" / "TDD.md"
    tdd.write_text(tdd.read_text().replace("| BR-09 |", "| BR-99 |"))
    (tmp_path / "docs" / "adr" / "0004-draft.md").write_text("# ADR 0004\n- Status: Proposed\n")
    monkeypatch.setattr(check_pack, "DOCS", tmp_path / "docs")
    gaps = check_pack.check()
    assert "BR-09 is not traced in TDD.md" in gaps and any(g.startswith("0004-draft.md: missing 'Date:'") for g in gaps)
