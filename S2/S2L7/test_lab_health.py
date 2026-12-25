import httpx

import lab_health


def test_keys_are_never_printed(monkeypatch, capsys):
    monkeypatch.setenv("OPENAI_API_KEY", "sk" + "-proj-" + "SECRET" * 4)  # fake, built at run time
    monkeypatch.setattr(lab_health, "check_tools", lambda: [])
    lab_health.report(lab_health.check_keys())
    out = capsys.readouterr().out
    assert "SECRET" not in out and "set (hidden)" in out


def test_live_checks_read_status_codes(monkeypatch):
    for k in lab_health.KEYS:
        monkeypatch.setenv(k, "x" * 30)
    monkeypatch.delenv("SN_INSTANCE_URL", raising=False)

    def handler(req: httpx.Request) -> httpx.Response:
        return httpx.Response(401 if "anthropic" in req.url.host else 200, json={})

    with httpx.Client(transport=httpx.MockTransport(handler)) as c:
        res = {c_.name: c_.detail for c_ in lab_health.live_checks(c)}
    assert res == {"OpenAI": "HTTP 200", "Anthropic": "HTTP 401", "Gemini": "HTTP 200"}


def test_missing_required_tool_fails(monkeypatch):
    monkeypatch.setattr(lab_health.shutil, "which", lambda n: None)
    monkeypatch.setattr(lab_health.sys, "executable", "")
    assert lab_health.report(lab_health.check_tools()) == 1
