"""Unit tests: parametrize, monkeypatch, a mocked transport and checks on what was sent."""
import httpx
import pytest

from sn_client import ServiceNowClient, ServiceNowError


def make(handler, sleeps):
    return ServiceNowClient("https://dev00000.service-now.com", "u", "p", transport=httpx.MockTransport(handler), sleep=sleeps.append)


@pytest.mark.parametrize("codes,expected_calls,expected_sleeps", [
    ([200], 1, []),
    ([503, 200], 2, [0.5]),
    ([429, 503, 200], 3, [0.5, 1.0]),
])
def test_retries_with_backoff(codes, expected_calls, expected_sleeps, sleeps):
    calls = []

    def handler(req):
        calls.append(req)
        return httpx.Response(codes[len(calls) - 1], json={"result": []})

    assert make(handler, sleeps).open_incidents() == []
    assert len(calls) == expected_calls and sleeps == expected_sleeps


def test_gives_up_and_raises_with_the_servicenow_message(sleeps):
    c = make(lambda req: httpx.Response(503, json={"error": {"message": "Instance hibernating"}}), sleeps)
    with pytest.raises(ServiceNowError, match="503: Instance hibernating"):
        c.open_incidents()
    assert sleeps == [0.5, 1.0]


def test_does_not_retry_a_client_error(sleeps):
    c = make(lambda req: httpx.Response(401, json={"error": {"message": "User Not Authenticated"}}), sleeps)
    with pytest.raises(ServiceNowError):
        c.open_incidents()
    assert sleeps == []


def test_query_sent_is_exactly_what_we_expect(sleeps):
    seen = {}

    def handler(req):
        seen.update(dict(req.url.params))
        return httpx.Response(200, json={"result": []})

    make(handler, sleeps).open_incidents(priority="1", limit=5)
    assert seen == {"sysparm_query": "state!=6^state!=7^priority=1^ORDERBYnumber", "sysparm_limit": "5",
                    "sysparm_fields": "sys_id,number,short_description,priority,state"}
