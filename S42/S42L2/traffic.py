"""Send a burst of questions to a running service so its /metrics page has something to show.

    python traffic.py --url http://127.0.0.1:9931 --n 300
"""
import argparse
import json
import random
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

QUESTIONS = json.loads((Path(__file__).parent / "questions.json").read_text(encoding="utf-8"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:9931")
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--workers", type=int, default=20)
    a = ap.parse_args()
    rng = random.Random(1)
    qs = [rng.choice(QUESTIONS) for _ in range(a.n)]
    with httpx.Client(base_url=a.url, timeout=30) as c, ThreadPoolExecutor(a.workers) as pool:
        codes = Counter(pool.map(lambda q: c.post("/answer", json={"question": q}).status_code, qs))
    print("status codes:", dict(sorted(codes.items())))


if __name__ == "__main__":
    main()
