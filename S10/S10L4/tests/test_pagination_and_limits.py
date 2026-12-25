import httpx

from partner_client import PartnerClient, retry_after_seconds


def test_cursor_pagination_returns_every_customer_once(server, store):
    c = PartnerClient(server, store, sleep=lambda s: None)
    ids = [x["id"] for x in c.iter_customers(limit=7)]
    assert len(ids) == 23 and len(set(ids)) == 23 and ids[0] == "cus_0001" and ids[-1] == "cus_0023"


def test_link_header_points_to_the_next_page(server, store):
    c = PartnerClient(server, store, sleep=lambda s: None)
    r = c.get("/v2/customers", limit=10)
    assert 'rel="next"' in r.headers["link"] and r.json()["next_cursor"]


def test_rate_limit_is_respected_and_nothing_is_lost(server, store):
    import partner_api
    partner_api.LIMITS.update(capacity=2.0, per_second=4.0)
    waits = []
    c = PartnerClient(server, store, sleep=lambda s: (waits.append(s), __import__("time").sleep(s)))
    ids = [x["id"] for x in c.iter_customers(limit=2)]          # 12 pages, only 2 per burst allowed
    assert len(set(ids)) == 23
    assert c.waits and all(w >= 1 for w in c.waits)             # Retry-After: 1 was honoured


def test_retry_after_parses_seconds_and_http_dates():
    assert retry_after_seconds("3") == 3
    assert retry_after_seconds("Wed, 21 Oct 2015 07:28:00 GMT") == 0.0     # a date in the past means "now"
    assert retry_after_seconds(None, default=2) == 2


def test_v1_offset_api_announces_deprecation_and_sunset(server, store):
    c = PartnerClient(server, store, sleep=lambda s: None)
    r = c.get("/v1/customers", page=3, per_page=10)
    assert r.headers["deprecation"].startswith("@") and "2027" in r.headers["sunset"]
    assert 'successor-version' in r.headers["link"] and len(r.json()["customers"]) == 3


def test_no_token_is_401(server):
    assert httpx.get(server + "/v2/customers").status_code == 401
