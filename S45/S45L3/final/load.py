"""Send steady traffic through the gateway and count who answered (X-Served-By) and with which status.

    python load.py 200                 # 200 requests to GET /vets, 10 at a time
    python load.py 200 --path /owners?lastName=
Standard library only.
"""
from __future__ import annotations

import sys
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

GATEWAY = "http://127.0.0.1:9980"


def one(path: str) -> tuple[str, int]:
    req = urllib.request.Request(GATEWAY + path, headers={"Accept": "application/json"})
    try:
        r = urllib.request.urlopen(req, timeout=10)
        r.read()
        return r.headers.get("X-Served-By", "monolith"), r.status
    except urllib.error.HTTPError as e:
        return e.headers.get("X-Served-By", "?"), e.code
    except OSError:
        return "no answer", 0


def run(n: int, path: str = "/vets", workers: int = 10) -> Counter:
    with ThreadPoolExecutor(workers) as pool:
        results = Counter(pool.map(lambda _: one(path), range(n)))
    for (who, status), count in sorted(results.items()):
        print(f"{count:>5}  {status}  served by {who}")
    return results


if __name__ == "__main__":
    args = sys.argv[1:]
    path = args[args.index("--path") + 1] if "--path" in args else "/vets"
    run(int(args[0]) if args else 100, path)
