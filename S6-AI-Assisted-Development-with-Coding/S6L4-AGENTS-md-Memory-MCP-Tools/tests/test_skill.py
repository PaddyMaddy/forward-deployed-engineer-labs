"""The release-notes skill: its frontmatter is valid and its script groups real git history correctly."""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / ".claude" / "skills" / "release-notes"


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n")
    return yaml.safe_load(text.split("---\n")[1])


def test_skill_and_subagent_frontmatter():
    fm = frontmatter(SKILL / "SKILL.md")
    assert fm["name"] == "release-notes" and len(fm["description"]) < 1536
    for agent in (ROOT / ".claude" / "agents").glob("*.md"):
        a = frontmatter(agent)
        assert a["name"] == agent.stem and a["description"]


@pytest.mark.skipif(shutil.which("git") is None, reason="git not installed")
def test_release_notes_from_a_real_repo(tmp_path):
    env = {"GIT_AUTHOR_NAME": "Paddy", "GIT_AUTHOR_EMAIL": "paddy@paddymaddy.com",
           "GIT_COMMITTER_NAME": "Paddy", "GIT_COMMITTER_EMAIL": "paddy@paddymaddy.com", "PATH": __import__("os").environ["PATH"]}

    def g(*a):
        subprocess.run(["git", *a], cwd=tmp_path, env=env, check=True, capture_output=True)

    g("init", "-q", "-b", "main")
    for i, msg in enumerate(["feat: categorize tickets", "chore: v0.1.0"]):
        (tmp_path / f"f{i}").write_text(msg); g("add", "."); g("commit", "-qm", msg)
    g("tag", "v0.1.0")
    for i, msg in enumerate(["feat(rules): add prioritize() (#12)", "fix: treat 'locked out' as access (#14)",
                             "docs: explain P1-P4", "feat(api)!: triage() returns a Triage object (#15)"]):
        (tmp_path / f"g{i}").write_text(msg); g("add", "."); g("commit", "-qm", msg)
    out = subprocess.run([sys.executable, str(SKILL / "scripts" / "release_notes.py"), "--version", "v0.2.0"],
                         cwd=tmp_path, env=env, capture_output=True, text=True, check=True).stdout
    assert out == (
        "## v0.2.0\n\n### Breaking changes\n- **api**: triage() returns a Triage object (#15)\n\n"
        "### Features\n- **api**: triage() returns a Triage object (#15)\n- **rules**: add prioritize() (#12)\n\n"
        "### Fixes\n- treat 'locked out' as access (#14)\n\n### Other changes\n- explain P1-P4\n")
