"""Transactions under concurrency, shown with two real database sessions (two connections).

    python concurrency.py        (DATABASE_URL, or a temporary PostgreSQL started by pgtemp.py)

1. Lost update: two agents log 2 hours each against the same support contract with read-modify-write.
2. SELECT ... FOR UPDATE: the second session waits for the first, nothing is lost.
3. Atomic UPDATE with a guard: no read at all, and the CHECK constraint stops negative balances.
4. Deadlock: two sessions lock two contracts in opposite order; PostgreSQL detects it, we retry.
"""
from __future__ import annotations

import threading
import time
from decimal import Decimal

import psycopg
from psycopg import errors

import normalize
import pgtemp

ACME, LONE_STAR = 0, 0          # customer ids, looked up by name in reset(): identity values can have gaps


def reset(url: str) -> None:
    global ACME, LONE_STAR
    with psycopg.connect(url, autocommit=True) as c:
        if c.execute("SELECT to_regclass('support_contracts')").fetchone()[0] is None:
            normalize.load(c)
        c.execute("UPDATE support_contracts SET hours_left = 10.00")
        ids = dict(c.execute("SELECT name, customer_id FROM customers").fetchall())
    ACME, LONE_STAR = ids["Acme Retail (sample)"], ids["Lone Star Foods (sample)"]


def balance(url: str) -> Decimal:
    with psycopg.connect(url) as c:
        return c.execute("SELECT hours_left FROM support_contracts WHERE customer_id = %s", (ACME,)).fetchone()[0]


def lost_update(url: str) -> Decimal:
    reset(url)
    a, b = psycopg.connect(url), psycopg.connect(url)        # each connection = one agent's session
    read = "SELECT hours_left FROM support_contracts WHERE customer_id = %s"
    write = "UPDATE support_contracts SET hours_left = %s WHERE customer_id = %s"
    ha = a.execute(read, (ACME,)).fetchone()[0]               # A reads 10.00
    hb = b.execute(read, (ACME,)).fetchone()[0]               # B reads 10.00 too
    a.execute(write, (ha - 2, ACME)); a.commit()              # A writes 8.00
    b.execute(write, (hb - 2, ACME)); b.commit()              # B writes 8.00: A's 2 hours are lost
    a.close(); b.close()
    return balance(url)


def for_update(url: str) -> tuple[Decimal, float]:
    reset(url)
    a, b = psycopg.connect(url), psycopg.connect(url)
    lock = "SELECT hours_left FROM support_contracts WHERE customer_id = %s FOR UPDATE"
    write = "UPDATE support_contracts SET hours_left = %s WHERE customer_id = %s"
    waited: list[float] = []

    def agent_b() -> None:
        t0 = time.perf_counter()
        hb = b.execute(lock, (ACME,)).fetchone()[0]           # blocks until A commits, then reads 8.00
        waited.append(time.perf_counter() - t0)
        b.execute(write, (hb - 2, ACME)); b.commit()

    ha = a.execute(lock, (ACME,)).fetchone()[0]               # A holds the row lock
    tb = threading.Thread(target=agent_b); tb.start()
    time.sleep(0.5)                                           # B is now waiting
    a.execute(write, (ha - 2, ACME)); a.commit()              # releases the lock
    tb.join(); a.close(); b.close()
    return balance(url), waited[0]


def atomic(url: str) -> tuple[Decimal, str]:
    reset(url)
    take = """UPDATE support_contracts SET hours_left = hours_left - %s
              WHERE customer_id = %s AND hours_left >= %s RETURNING hours_left"""
    with psycopg.connect(url) as a, psycopg.connect(url) as b:
        a.execute(take, (2, ACME, 2))                                   # A takes 2 hours (row locked until commit)
        tb = threading.Thread(target=lambda: (b.execute(take, (2, ACME, 2)), b.commit()))
        tb.start()                                                      # B waits for A's lock, then works on 8.00
        time.sleep(0.3)
        a.commit(); tb.join()
        row = b.execute(take, (7, ACME, 7)).fetchone()                 # only 6.00 left: guard says no
        b.rollback()
        try:
            b.execute("UPDATE support_contracts SET hours_left = hours_left - 7 WHERE customer_id = %s", (ACME,))
            msg = "no error"
        except errors.CheckViolation as e:
            msg = f"CheckViolation: {e.diag.message_primary}"
            b.rollback()
    return balance(url), ("guard refused 7 hours" if row is None else "guard failed") + "; " + msg


def with_retry(url: str, work, attempts: int = 3) -> int:
    for attempt in range(1, attempts + 1):
        try:
            with psycopg.connect(url) as c:
                work(c)
            return attempt
        except (errors.DeadlockDetected, errors.SerializationFailure):
            time.sleep(0.1 * attempt)
    raise RuntimeError("gave up")


def deadlock(url: str) -> list[str]:
    reset(url)
    log: list[str] = []
    a, b = psycopg.connect(url), psycopg.connect(url)
    move = "UPDATE support_contracts SET hours_left = hours_left + %s WHERE customer_id = %s"

    def second_step_a() -> None:
        try:
            a.execute(move, (1, LONE_STAR)); a.commit(); log.append("A committed")
        except errors.DeadlockDetected as e:
            a.rollback(); log.append(f"A: {type(e).__name__}: {e.diag.message_primary}")

    a.execute(move, (-1, ACME))                               # A locks Acme
    b.execute(move, (-1, LONE_STAR))                              # B locks Lone Star
    ta = threading.Thread(target=second_step_a); ta.start()   # A now waits for Lone Star
    time.sleep(0.3)
    try:
        b.execute(move, (1, ACME)); b.commit(); log.append("B committed")    # B waits for Acme: a cycle
    except errors.DeadlockDetected as e:
        b.rollback(); log.append(f"B: {type(e).__name__}: {e.diag.message_primary}")
    ta.join(); a.close(); b.close()

    def transfer(c: psycopg.Connection) -> None:              # the fix: retry, and lock rows in a fixed order
        for customer, delta in sorted([(LONE_STAR, 1), (ACME, -1)]):
            c.execute(move, (delta, customer))
    log.append(f"retry with ordered locks: done in {with_retry(url, transfer)} attempt(s)")
    return sorted(log[:2]) + log[2:]


def main() -> None:
    with pgtemp.server() as url:
        if url is None:
            raise SystemExit("No PostgreSQL: set DATABASE_URL or pip install embedded-postgres")
        print(f"1. lost update:        balance {lost_update(url)} (expected 6.00: one agent's 2 hours vanished)", flush=True)
        bal, waited = for_update(url)
        print(f"2. SELECT FOR UPDATE:  balance {bal} (B waited {waited:.1f} s for A's lock)", flush=True)
        bal, note = atomic(url)
        print(f"3. atomic UPDATE:      balance {bal} ({note})", flush=True)
        print("4. deadlock:")
        for line in deadlock(url):
            print("   " + line, flush=True)


if __name__ == "__main__":
    main()
