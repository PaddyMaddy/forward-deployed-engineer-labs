"""Checks that need no npm install: the TypeScript unit tests run on Node's built-in type stripping; HTML/CSS basics."""
import re
import shutil
import subprocess
from html.parser import HTMLParser
from pathlib import Path

import pytest

ROOT = Path(__file__).parent


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js not installed")
def test_typescript_unit_tests_pass_on_node():
    p = subprocess.run(["node", "--test", "--test-reporter=tap", "src/tickets.test.ts"], cwd=ROOT, capture_output=True, text=True)
    assert p.returncode == 0, p.stdout + p.stderr
    assert re.search(r"# pass 3", p.stdout) and "# fail 0" in p.stdout


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


def test_page_is_responsive_and_accessible():
    p = Tags()
    p.feed((ROOT / "public" / "index.html").read_text(encoding="utf-8"))
    assert ("meta", {"name": "viewport", "content": "width=device-width, initial-scale=1"}) in p.tags
    assert any(t == "html" and a.get("lang") for t, a in p.tags)
    assert any(t == "label" and a.get("for") == "priority" for t, a in p.tags)
    css = (ROOT / "public" / "styles.css").read_text(encoding="utf-8")
    for needle in ("@media (min-width: 48rem)", "prefers-color-scheme: dark", "grid-template-columns: repeat(auto-fill", "@container"):
        assert needle in css
