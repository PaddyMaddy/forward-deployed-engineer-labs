import logging
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import demo  # noqa: E402
from app import log_filter, store  # noqa: E402
from app.redaction import pseudonymize, redact  # noqa: E402


def test_redaction_and_pseudonyms():
    fake_key = "sk" + "-proj-" + "X" * 24                               # built at run time: no key-shaped string in the file
    text, found = redact(f"mail paddy@paddymaddy.com, +1 555-010-4477, key {fake_key}, password: hunter22")
    assert "[EMAIL]" in text and "[PHONE]" in text and "[SECRET]" in text and "hunter22" not in text
    assert pseudonymize("Paddy@PaddyMaddy.com") == pseudonymize("paddy@paddymaddy.com") != pseudonymize("maddy@paddymaddy.com")


def test_log_filter(tmp_path):
    log = log_filter.setup(str(tmp_path / "app.txt"))
    log.info("user %s said %s", "maddy@paddymaddy.com", "my password is X1")
    for h in log.handlers:
        h.flush()
    assert "maddy@paddymaddy.com" not in (tmp_path / "app.txt").read_text() and "X1" not in (tmp_path / "app.txt").read_text()


def test_retention_hold_erasure_and_chain(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    demo.main(str(tmp_path / "c.db"), str(tmp_path / "log.txt"))
    for h in logging.getLogger("pm.copilot").handlers:
        h.close()
    db = sqlite3.connect(tmp_path / "c.db")
    assert [r[0] for r in db.execute("SELECT id FROM conversations ORDER BY id")] == [4, 5]
    ok, broken_at = store.verify_chain(db)
    assert not ok and broken_at == 8


def test_audit_is_append_only():
    db = store.connect()
    store.audit(db, "a", "x", "r", {}, datetime.now(timezone.utc).isoformat())
    try:
        db.execute("DELETE FROM audit_log")
        raise AssertionError("delete should fail")
    except sqlite3.DatabaseError:
        pass
