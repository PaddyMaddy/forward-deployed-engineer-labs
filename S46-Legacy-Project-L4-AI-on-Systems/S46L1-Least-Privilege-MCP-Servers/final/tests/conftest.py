import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture(autouse=True)
def isolated_logs(tmp_path, monkeypatch):
    """Keep call logs and audit files of each test in its own temporary folder."""
    import servers.common as common
    monkeypatch.setattr(common, "CALL_LOG", tmp_path / "mcp-calls.jsonl")
    monkeypatch.delenv("ALLOW_WRITES", raising=False)
    yield
