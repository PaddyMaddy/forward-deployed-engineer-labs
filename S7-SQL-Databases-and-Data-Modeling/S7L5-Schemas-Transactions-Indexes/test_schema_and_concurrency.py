import psycopg

import concurrency
import normalize


def test_normalize_removes_duplicates(pg_url):
    with psycopg.connect(pg_url, autocommit=True) as c:
        counts = normalize.load(c)
        assert counts == {"customers": 3, "contacts": 5, "tickets": 6, "tags": 6, "ticket_tags": 9, "support_contracts": 3}
        # Dana Kim appears twice in the spreadsheet with different case: one contact, two tickets
        assert c.execute("""SELECT count(*) FROM tickets t JOIN contacts k USING (contact_id)
                            WHERE lower(k.email) = 'dana@example.com'""").fetchone()[0] == 2


def test_lost_update_happens_without_locks(pg_url):
    assert str(concurrency.lost_update(pg_url)) == "8.00"


def test_for_update_serialises_the_writers(pg_url):
    balance, waited = concurrency.for_update(pg_url)
    assert str(balance) == "6.00" and waited >= 0.4


def test_atomic_update_and_check_constraint(pg_url):
    balance, note = concurrency.atomic(pg_url)
    assert str(balance) == "6.00" and note.startswith("guard refused 7 hours; CheckViolation")


def test_deadlock_is_detected_and_retry_succeeds(pg_url):
    log = concurrency.deadlock(pg_url)
    assert sum("DeadlockDetected" in line for line in log[:2]) == 1
    assert sum("committed" in line for line in log[:2]) == 1
    assert log[2] == "retry with ordered locks: done in 1 attempt(s)"
