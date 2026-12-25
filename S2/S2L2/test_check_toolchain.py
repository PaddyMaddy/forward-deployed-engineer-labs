import check_toolchain as ct


def test_parse_version_handles_tool_formats():
    assert ct.parse_version("Python 3.13.18") == (3, 13, 18)
    assert ct.parse_version("v26.13.0") == (26, 13, 0)
    assert ct.parse_version("git version 2.52.0.windows.1") == (2, 52, 0)
    assert ct.parse_version("Docker Compose version v2.40.3") == (2, 40, 3)
    assert ct.parse_version("uv 0.13.10 (x86_64-unknown-linux-gnu)") == (0, 13, 10)
    assert ct.parse_version("no digits") is None


def test_missing_required_tool_fails(monkeypatch, capsys):
    monkeypatch.setattr(ct, "TOOLS", [("Nope", ["definitely-not-a-tool-xyz", "--version"], (1, 0), True)])
    assert ct.main() == 1
    assert "MISSING" in capsys.readouterr().out
