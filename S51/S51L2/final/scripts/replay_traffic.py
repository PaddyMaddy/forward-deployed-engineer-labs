"""Replay a day of claim-status requests through the facade in-process (python scripts/replay_traffic.py [mode] [percent])."""
from __future__ import annotations

import asyncio
import json
import sys
from collections import Counter
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from facade.app import create_app  # noqa: E402
from facade.parity import report  # noqa: E402
from legacy.clm1998 import app as legacy_app  # noqa: E402
from new_service.claims_status import create_app as new_app  # noqa: E402


async def main(mode: str = "shadow", percent: int = 0) -> dict:
    flags = ROOT / "config" / "flags.json"
    flags.write_text(json.dumps({"claim_status": {"mode": mode, "new_percent": percent}}, indent=1), encoding="utf-8")
    log = ROOT / "parity" / "parity.jsonl"
    log.unlink(missing_ok=True)
    legacy = httpx.AsyncClient(transport=httpx.ASGITransport(app=legacy_app), base_url="http://clm1998.local")
    new = httpx.AsyncClient(transport=httpx.ASGITransport(app=new_app()), base_url="http://claims-status.local")
    facade = httpx.AsyncClient(transport=httpx.ASGITransport(app=create_app(legacy, new, flags, log)), base_url="http://facade.local")
    served = Counter()
    for no in (ROOT / "data" / "status_requests.txt").read_text().split():
        r = await facade.get(f"/claims/{no}/status")
        served[r.headers.get("X-Served-By", str(r.status_code))] += 1
    print(f"mode={mode} percent={percent} served_by={dict(served)}")
    if mode == "shadow":
        out = report(log)
        print(f"parity {out['parity']:.2%} over {out['compared']} requests; mismatched fields {out['mismatched_fields']}")
        for e in out["examples"]:
            print("  e.g.", e)
        return out
    return dict(served)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "shadow", int(sys.argv[2]) if len(sys.argv) > 2 else 0))
