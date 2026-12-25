"""Run on the emulators, or on real servers when MONGO_URL and REDIS_URL are set (see clients.py)."""
import pytest

import cache
import clients
import ticket_docs

TEST_DB = "servicedesk_test"          # never the demo database: load() empties the collection


@pytest.fixture
def col():
    client, _ = clients.mongo()
    client.drop_database(TEST_DB)
    c = client[TEST_DB]["tickets"]
    ticket_docs.load(c)
    ticket_docs.ensure_indexes(c)
    yield c
    client.drop_database(TEST_DB)


@pytest.fixture
def r():
    client, _ = clients.redis_client()

    def clean():
        for key in ["k", "lock:k", "session:s1", *client.scan_iter("rate:c1:*")]:     # only the keys of these tests
            client.delete(key)

    clean()
    yield client
    clean()


def test_indexes(col):
    assert ticket_docs.ensure_indexes(col) == ["_id_", "customer_recent", "status_priority", "tags"]


def test_queries(col):
    assert ticket_docs.open_for_customer(col, 3) == ["INC0010005", "INC0010002"]
    assert ticket_docs.add_comment(col, "INC0010002", "Maddy", "Asked for logs.") == 1
    assert col.find_one({"_id": "INC0010002"})["status"] == "in_progress"
    assert ticket_docs.open_by_tag(col) == [("vpn", 2), ("export", 1), ("hardware", 1), ("network", 1), ("payroll", 1), ("safety", 1)]


def test_cache_aside_hits_after_first_call(r):
    calls = []
    rc = cache.ReportCache(r, ttl=30)
    for _ in range(3):
        assert rc.get_or_compute("k", lambda: calls.append(1) or {"v": 1}) == {"v": 1}
    assert calls == [1] and (rc.hits, rc.misses) == (2, 1)
    assert 0 < r.ttl("k") <= 30
    rc.invalidate("k")
    rc.get_or_compute("k", lambda: calls.append(1) or {"v": 2})
    assert len(calls) == 2


def test_rate_limit_and_session(r):
    assert [cache.allow_request(r, "c1", limit=3) for _ in range(5)] == [True, True, True, False, False]
    assert cache.save_session(r, "s1", "paddy@paddymaddy.com") == {"user": "paddy@paddymaddy.com", "role": "agent"}
    assert 0 < r.ttl("session:s1") <= 1800
