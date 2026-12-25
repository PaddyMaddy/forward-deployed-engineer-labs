import shutil
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).parent


@pytest.mark.skipif(shutil.which("git") is None, reason="git not installed")
def test_merge_vs_rebase(tmp_path):
    shutil.copy(HERE / "git_lab.sh", tmp_path)
    out = subprocess.run([shutil.which("bash"), "git_lab.sh"], cwd=tmp_path, capture_output=True, text=True, check=True).stdout
    merge, rebase = out.split("=== REBASE")[0], out.split("=== REBASE")[1].split("=== RELEASE")[0]
    assert "Merge branch 'feature/search'" in merge and "|\\" in merge
    assert "|" not in rebase.replace("REBASE: replays", "")
    assert rebase.strip().splitlines()[1].strip().endswith("fix(search): return the query")
    assert "v1.1.0" in out.split("=== RELEASE")[1]
