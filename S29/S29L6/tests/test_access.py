from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from ai_access.retriever import Index, load
from audit.audit_log import AuditLog
from keys.api_keys import KeyStore
from keys.secret_store import CachedStore

HERE = Path(__file__).resolve().parents[1]
INDEX = Index(load(HERE / "data" / "documents.jsonl"))


def ids(docs):
    return [d.id for d in docs]


def test_no_acl_leaks_hr_document():
    assert "HR-201" in ids(INDEX.search_no_acl("payroll salary"))


@pytest.mark.parametrize("groups, must, never", [({"support"}, "SUP-301", "HR-201"), ({"finance"}, "KB-102", "HR-201"), ({"hr"}, "HR-201", "KB-102")])
def test_acl_filter(groups, must, never):
    got = ids(INDEX.search("payroll salary", groups))
    assert must in got and never not in got


def test_all_staff_documents_for_everyone():
    assert ids(INDEX.search("vpn drops", {"support"}))[0] == "KB-101"


def test_key_rotation_overlap_and_revoke():
    clock = {"now": datetime(2026, 11, 30, tzinfo=timezone.utc)}
    ks = KeyStore(now=lambda: clock["now"])
    old = ks.issue("job")
    assert all(old not in r.digest for r in ks.records.values())          # only the hash is stored
    new = ks.rotate("job")
    assert ks.verify(old) == ks.verify(new) == "job"
    clock["now"] += timedelta(hours=25)
    assert ks.verify(old) is None and ks.verify(new) == "job"
    ks.revoke("job")
    assert ks.verify(new) is None and ks.verify("pmk_nothing") is None


def test_audit_chain_detects_edit(tmp_path):
    log = AuditLog(tmp_path / "a.jsonl")
    for i in range(3):
        log.write("paddy", "ai.ask", n=i)
    assert log.verify() == (True, None)
    lines = (tmp_path / "a.jsonl").read_text().splitlines()
    (tmp_path / "a.jsonl").write_text("\n".join([lines[0], lines[2]]) + "\n")   # delete a line
    assert log.verify() == (False, 2)


def test_secret_cache_picks_up_rotation_after_ttl():
    class Inner:
        value = "v1"
        def get(self, name):
            return self.value
    t = {"now": 0.0}
    inner = Inner()
    store = CachedStore(inner, ttl=300, clock=lambda: t["now"])
    assert store.get("db-password") == "v1"
    inner.value = "v2"
    assert store.get("db-password") == "v1"
    t["now"] = 301
    assert store.get("db-password") == "v2"
