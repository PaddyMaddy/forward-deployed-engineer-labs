import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_portfolio as bp  # noqa: E402


def test_builds_reports_and_links_resolve():
    text = bp.build_reports().read_text()
    assert "## claims-modernization" in text and "| route_accuracy | 1.0 |" in text
    assert bp.check() == []


def test_catches_broken_link_and_private_marker(tmp_path, monkeypatch):
    import shutil
    shutil.copytree(ROOT, tmp_path / "p", ignore=shutil.ignore_patterns("tests", "__pycache__", ".git"))
    readme = tmp_path / "p" / "README.md"
    readme.write_text(readme.read_text() + "\n[old deck](talks/missing.md)\nThis slide is confidential.\n")
    monkeypatch.setattr(bp, "ROOT", tmp_path / "p")
    probs = bp.check()
    assert "README.md: broken link talks/missing.md" in probs and "README.md: marked not for public sharing" in probs
