import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from check_submission import check  # noqa: E402


def test_sample_submission_passes():
    assert check(ROOT / "sample-submission") == []


def test_empty_template_lists_what_is_missing(tmp_path):
    shutil.copytree(ROOT / "templates", tmp_path / "me")
    probs = check(tmp_path / "me")
    assert any("projects (need 3)" in x for x in probs) and any("STAR stories" in x for x in probs)
