import json
import shutil
from pathlib import Path

import check_agent_configs as cc

ROOT = Path(__file__).parent.parent      # the project root (where .claude/ and .codex/ live)


def test_shipped_configs_pass():
    assert all(ok for _, ok, _ in cc.check(ROOT))


def test_bypass_mode_is_caught(tmp_path):
    for p in (".claude", ".codex", ".github", "AGENTS.md"):
        src = ROOT / p
        (shutil.copytree if src.is_dir() else shutil.copy)(src, tmp_path / p)
    s = json.loads((tmp_path / ".claude/settings.json").read_text())
    s["permissions"]["defaultMode"] = "bypassPermissions"
    (tmp_path / ".claude/settings.json").write_text(json.dumps(s))
    failed = [name for name, ok, _ in cc.check(tmp_path) if not ok]
    assert failed == ["Claude Code: starts in a safe mode"]
