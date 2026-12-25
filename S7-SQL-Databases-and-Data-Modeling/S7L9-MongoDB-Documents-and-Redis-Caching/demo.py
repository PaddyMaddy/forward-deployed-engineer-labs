"""MongoDB documents and Redis caching, end to end.   python demo.py"""
from __future__ import annotations

import time

import cache
import ticket_docs
from clients import mongo, redis_client


def slow_backlog_report() -> dict:
    time.sleep(0.4)                                          # stands in for a heavy SQL aggregation
    return {"open": 4, "by_priority": {"P1": 1, "P2": 2, "P3": 1}}


def main() -> None:
    client, kind = mongo()
    print(f"MongoDB: {kind}")
    col = client["servicedesk"]["tickets"]
    print("  inserted:", ticket_docs.load(col))
    print("  indexes: ", ", ".join(ticket_docs.ensure_indexes(col)))
    print("  open for customer 3:", ticket_docs.open_for_customer(col, 3))
    print("  comments on INC0010002 after $push:", ticket_docs.add_comment(col, "INC0010002", "Maddy", "Asked for VPN client logs."))
    print("  open tickets by tag:", ticket_docs.open_by_tag(col))

    r, kind = redis_client()
    print(f"Redis: {kind}")
    rc = cache.ReportCache(r, ttl=60)
    for label in ("first call", "second call"):
        t0 = time.perf_counter()
        rc.get_or_compute("report:backlog", slow_backlog_report)
        print(f"  {label:12} {1000 * (time.perf_counter() - t0):6.1f} ms   hits={rc.hits} misses={rc.misses}")
    print("  TTL left:", r.ttl("report:backlog"), "s")
    rc.invalidate("report:backlog")
    print("  after invalidate, key exists:", bool(r.exists("report:backlog")))
    print("  rate limit (5 per minute):", [cache.allow_request(r, "paddy@paddymaddy.com") for _ in range(7)])
    print("  session:", cache.save_session(r, "s-123", "maddy@paddymaddy.com"))


if __name__ == "__main__":
    main()
