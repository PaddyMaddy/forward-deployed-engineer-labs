"""Offline tests: tools validate arguments, every adapter completes the loop through the real SDKs (scripted APIs),
retries only retry what can recover, fallback switches provider, keys never reach the logs."""
import io
import json
import logging
import sys
from pathlib import Path

import anthropic
import httpx
import httpx2
import openai
import pytest
from google import genai
from google.genai import types

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "offline")]

import scripted_models as sm  # noqa: E402
from adapters import AnthropicAdapter, GeminiAdapter, OpenAIAdapter  # noqa: E402
from keys import KEY_SHAPES, RedactKeys, get_key, mask  # noqa: E402
from loop import run  # noqa: E402
from resilience import is_retryable, retry, with_fallback  # noqa: E402
from tools import Toolbox, in_process_mock  # noqa: E402

KEY = "test-" + "k" * 20
Q = "Status of INC0010002?"


@pytest.fixture
def tools():
    return Toolbox(in_process_mock())


def test_tool_arguments_are_validated_before_any_call(tools):
    res, err = tools.run("get_incident", {"number": "12345"})
    assert err and res["error"] == "invalid arguments"
    res, err = tools.run("delete_everything", {})
    assert err and "unknown tool" in res["error"]
    res, err = tools.run("get_incident", {"number": "INC0010002"})
    assert not err and res["priority"] == "2"


def test_work_note_round_trip(tools):
    assert tools.run("add_work_note", {"number": "INC0010004", "note": "Battery replaced"}) == ({"ok": True, "number": "INC0010004"}, False)


def test_openai_tool_format_and_loop(tools):
    t, state = sm.openai_transport()
    ad = OpenAIAdapter(openai.OpenAI(api_key=KEY, max_retries=0, http_client=httpx2.Client(transport=t)))
    assert ad.tools[0]["strict"] is True and ad.tools[0]["parameters"]["additionalProperties"] is False
    out = run(ad, tools, Q)
    assert out["steps"] == 2 and "priority 2" in out["answer"] and [x["tool"] for x in out["trace"]] == ["get_incident", "search_knowledge"]


def test_anthropic_loop_uses_auto_tool_choice(tools):
    t, _ = sm.anthropic_transport()
    sent = []

    def record(req):
        sent.append(json.loads(req.content))
        return t.handle_request(req)
    ad = AnthropicAdapter(anthropic.Anthropic(api_key=KEY, max_retries=0, http_client=httpx2.Client(transport=httpx2.MockTransport(record))))
    out = run(ad, tools, Q)
    assert [body["tool_choice"] for body in sent] == [{"type": "auto"}] * 2
    assert "KB0010001" in out["answer"] and ad.messages[-2]["content"][0]["type"] == "tool_result"
    assert ad.messages[-1]["role"] == "assistant"


def test_gemini_loop(tools):
    t, _ = sm.gemini_transport()
    ad = GeminiAdapter(genai.Client(api_key=KEY, http_options=types.HttpOptions(httpx_client=httpx.Client(transport=t))))
    assert "INC0010002" in run(ad, tools, Q)["answer"]


class Err(Exception):
    def __init__(self, status_code):
        self.status_code = status_code


def test_retry_policy():
    assert is_retryable(Err(429)) and is_retryable(Err(503)) and is_retryable(Err(529))
    assert not is_retryable(Err(400)) and not is_retryable(Err(401))
    calls, waits = [], []

    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise Err(503)
        return "ok"
    assert retry(flaky, sleep=waits.append, rng=lambda: 1.0) == "ok" and waits == [0.5, 1.0]
    with pytest.raises(Err):
        retry(lambda: (_ for _ in ()).throw(Err(401)), sleep=waits.append)
    assert len(waits) == 2                                  # no retry on 401


def test_fallback_switches_provider(tools):
    bad, _ = sm.openai_transport(always_fail=True)
    good, _ = sm.anthropic_transport(fail_first=1)          # backup is overloaded once (529), then answers
    p = OpenAIAdapter(openai.OpenAI(api_key=KEY, max_retries=0, http_client=httpx2.Client(transport=bad)))
    b = AnthropicAdapter(anthropic.Anthropic(api_key=KEY, max_retries=0, http_client=httpx2.Client(transport=good)))
    used, out, failures = with_fallback([("openai", lambda: run(p, tools, Q)), ("anthropic", lambda: run(b, tools, Q))], sleep=lambda s: None)
    assert used == "anthropic" and failures == ["openai: InternalServerError 503"] and "priority 2" in out["answer"]


def test_keys_never_reach_logs(monkeypatch):
    fake = "sk-" + "proj-" + "Z9" * 12
    stream = io.StringIO()
    h = logging.StreamHandler(stream)
    h.addFilter(RedactKeys())
    lg = logging.getLogger("t-keys")
    lg.addHandler(h)
    lg.warning("key=%s", fake)
    assert fake not in stream.getvalue() and "[REDACTED]" in stream.getvalue()
    assert KEY_SHAPES.search("AIza" + "x" * 35) and mask(fake).startswith("sk-p")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="never in code"):
        get_key("OPENAI_API_KEY")


def test_litellm_router_falls_back_offline():
    import litellm_router
    r = litellm_router.router().completion(model="triage-primary", messages=litellm_router.MESSAGES)
    assert "backup" in r.choices[0].message.content
