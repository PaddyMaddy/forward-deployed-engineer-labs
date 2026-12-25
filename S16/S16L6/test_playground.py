"""Offline tests: every provider adapter sends the request its official SDK expects (mocked HTTP), and the
token / cost / check helpers behave. No keys or network needed."""
import json

import httpx
import httpx2
import pytest

import compare
import providers
import tokens_and_cost as tc
from patterns import ALL


def fake_key():
    return "test-" + "k" * 16                        # built at run time, never a real key


def recorder(body):
    seen = []

    def handler(request):
        seen.append({"url": str(request.url), "json": json.loads(request.content), "headers": {k.lower(): v for k, v in request.headers.items()}})
        return httpx2.Response(200, json=body)
    return seen, handler


def test_openai_responses_request(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", fake_key())
    seen, h = recorder({"id": "resp_1", "object": "response", "created_at": 1, "model": "gpt-6.2-sol", "status": "completed",
                        "output": [{"type": "message", "id": "m1", "role": "assistant", "status": "completed",
                                    "content": [{"type": "output_text", "text": "network", "annotations": []}]}],
                        "usage": {"input_tokens": 40, "output_tokens": 2, "total_tokens": 42, "input_tokens_details": {"cached_tokens": 0},
                                  "output_tokens_details": {"reasoning_tokens": 0}}, "parallel_tool_calls": True, "tool_choice": "auto", "tools": []})
    r = providers.complete("openai", "ticket", "be brief", http_client=httpx2.Client(transport=httpx2.MockTransport(h)))
    assert seen[0]["url"].endswith("/v1/responses")
    assert seen[0]["json"] == {"model": "gpt-6.2-sol", "instructions": "be brief", "input": "ticket", "max_output_tokens": 300,
                               "reasoning": {"effort": "low"}}
    assert (r.text, r.input_tokens, r.output_tokens) == ("network", 40, 2)


def test_anthropic_messages_request(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", fake_key())
    seen, h = recorder({"id": "msg_1", "type": "message", "role": "assistant", "model": "claude-haiku-5-5",
                        "content": [{"type": "text", "text": "network"}], "stop_reason": "end_turn", "stop_sequence": None,
                        "usage": {"input_tokens": 41, "output_tokens": 2}})
    r = providers.complete("anthropic", "ticket", "be brief", http_client=httpx2.Client(transport=httpx2.MockTransport(h)))
    body = seen[0]["json"]
    assert seen[0]["url"].endswith("/v1/messages") and body["system"] == "be brief" and body["output_config"] == {"effort": "low"}
    assert "temperature" not in body and "top_p" not in body
    h = seen[0]["headers"]
    assert fake_key() in h.get("x-api-key", "") + h.get("authorization", "") and "anthropic-version" in h
    assert r.text == "network"


def test_gemini_generate_content_request(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", fake_key())
    seen = []

    def h(request):
        seen.append({"url": str(request.url), "json": json.loads(request.content)})
        return httpx.Response(200, json={"candidates": [{"content": {"role": "model", "parts": [{"text": "network"}]}, "finishReason": "STOP"}],
                                         "usageMetadata": {"promptTokenCount": 39, "candidatesTokenCount": 1, "totalTokenCount": 40}})
    r = providers.complete("gemini", "ticket", "be brief", temperature=0.0, http_client=httpx.Client(transport=httpx.MockTransport(h)))
    assert ":generateContent" in seen[0]["url"] and "gemini-3.5-flash-lite" in seen[0]["url"]
    assert seen[0]["json"]["systemInstruction"]["parts"][0]["text"] == "be brief"
    assert seen[0]["json"]["generationConfig"] == {"temperature": 0.0, "maxOutputTokens": 300}
    assert (r.text, r.input_tokens) == ("network", 39)


@pytest.mark.parametrize("provider,url", [("groq", "https://api.groq.com/openai/v1/chat/completions"), ("ollama", "http://localhost:11434/v1/chat/completions")])
def test_openai_compatible_providers(monkeypatch, provider, url):
    monkeypatch.setenv("GROQ_API_KEY", fake_key())
    seen, h = recorder({"id": "c1", "object": "chat.completion", "created": 1, "model": "m", "choices": [{"index": 0, "finish_reason": "stop",
                        "message": {"role": "assistant", "content": "network"}}], "usage": {"prompt_tokens": 50, "completion_tokens": 2, "total_tokens": 52}})
    r = providers.complete(provider, "ticket", "be brief", temperature=0.2, http_client=httpx2.Client(transport=httpx2.MockTransport(h)))
    assert seen[0]["url"] == url and seen[0]["json"]["messages"][0] == {"role": "system", "content": "be brief"}
    assert seen[0]["json"]["temperature"] == 0.2
    assert r.output_tokens == 2


@pytest.mark.parametrize("provider", ["openai", "anthropic"])
def test_sampling_parameters_are_refused_for_current_frontier_models(provider):
    with pytest.raises(ValueError, match="reject temperature"):
        providers.complete(provider, "x", temperature=0)


def test_missing_key_is_a_clear_error(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="OPENAI_API_KEY is not set"):
        providers.complete("openai", "x")


def test_cost_and_tokens():
    assert tc.cost("openai/gpt-6.2-sol", 1_000_000, 0) == 2.0
    assert round(tc.cost("groq/openai/gpt-oss-20b", 200, 24) * 1000, 4) == 0.0222
    assert tc.count_openai("hello world") == 2
    sizes = [tc.count_openai("\n".join(b())) for b in ALL.values()]
    assert sizes[2] == max(sizes)                     # few-shot is the longest prompt


def test_checker():
    assert compare.check('- facts\n{"queue": "network", "priority": 2}') == "PASS"
    assert compare.check("network") == "no JSON" and compare.check('{"queue": "access"}') == "queue=access"


def test_compare_runs_on_samples_without_keys(monkeypatch):
    for k in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "GROQ_API_KEY"):
        monkeypatch.delenv(k, raising=False)
    rows = compare.run(["openai", "anthropic", "gemini", "groq", "ollama"], "few-shot")
    assert all(r["source"] == "SAMPLE" and r["check"] == "PASS" for r in rows)
