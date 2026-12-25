"""Make data/traffic.jsonl: 300 requests from 60 sample users, mixed customers (deterministic)."""
import json
import random
from pathlib import Path

rnd = random.Random(42)
rows = [{"path": "/api/invoices", "params": {"customer": rnd.choice(["1000100", "1000100", "1000101"])}, "user": f"user{rnd.randint(1, 60):02d}"}
        for _ in range(300)]
Path("data").mkdir(exist_ok=True)
Path("data/traffic.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
print(f"wrote {len(rows)} requests to data/traffic.jsonl")
