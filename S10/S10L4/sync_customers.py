"""Pull every customer from the partner API, page by page, staying inside its rate limit.

python sync_customers.py --limit 4
"""
from __future__ import annotations

import argparse
import time

from partner_client import CredentialStore, PartnerClient


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:9010")
    ap.add_argument("--limit", type=int, default=10)
    a = ap.parse_args()
    client = PartnerClient(a.base_url, CredentialStore())
    t0, seen = time.monotonic(), []
    for c in client.iter_customers(limit=a.limit):
        seen.append(c["id"])
    print(f"customers: {len(seen)} (unique {len(set(seen))}) first {seen[0]} last {seen[-1]}")
    print(f"HTTP calls: {client.calls}, 429 waits: {len(client.waits)} {client.waits}")
    print(f"took {time.monotonic() - t0:.1f}s")


if __name__ == "__main__":
    main()
