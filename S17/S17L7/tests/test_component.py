import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "offline")]

from fastapi.testclient import TestClient  # noqa: E402

from triage_component import demo  # noqa: E402
from triage_component.api import app  # noqa: E402
from triage_component.schemas import TriageAnswer  # noqa: E402


def test_end_to_end_cases():
    results = demo.main()
    normal, outage, repaired, injection = results
    assert normal["decision"] == "AUTO" and normal["provider"] == "openai" and normal["tools"] == ["get_incident", "search_knowledge"]
    assert normal["answer"]["kb_used"] == ["KB0010001"] and normal["answer"]["priority"] == 2
    assert outage["provider"] == "anthropic" and outage["failures"] == ["openai: InternalServerError 503"]
    assert repaired["repairs"] == 1 and repaired["answer"]["priority"] == 1 and repaired["decision"] == "AUTO"
    assert injection["decision"] == "HUMAN" and injection["answer"]["needs_human"] is True


def test_all_providers_down_goes_to_a_person():
    import anthropic
    import httpx2
    import openai
    import scripted_apis as api
    from triage_component.adapters import AnthropicAdapter, OpenAIAdapter
    from triage_component.component import TriageComponent
    from triage_component.tools import Toolbox, in_process_mock
    ot, _ = api.openai_api(always_fail=True)
    at, _ = api.anthropic_api(fail=99)
    c = TriageComponent([("openai", OpenAIAdapter(openai.OpenAI(api_key="t", max_retries=0, http_client=httpx2.Client(transport=ot)))),
                         ("anthropic", AnthropicAdapter(anthropic.Anthropic(api_key="t", max_retries=0, http_client=httpx2.Client(transport=at))))],
                        Toolbox(in_process_mock()), sleep=lambda s: None)
    r = c.handle("VPN down")
    assert r.decision == "HUMAN" and r.answer is None and "all providers failed" in r.problems[0]


def test_schema_is_strict():
    s = TriageAnswer.model_json_schema()
    assert s["additionalProperties"] is False and s["properties"]["priority"]["maximum"] == 4


def test_api_health():
    assert TestClient(app).get("/healthz").json() == {"status": "ok"}
