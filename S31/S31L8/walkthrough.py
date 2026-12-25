"""Strangle the invoices capability out of the monolith, end to end, in one run (no ports: everything in-process).

    python walkthrough.py
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

import httpx
from fastapi.testclient import TestClient

import lab.gateway as gw
import lab.invoice_service as svc
import lab.monolith as mono
from equivalence import compare
from lab.db import connect, outbox
from lab.sync import initial_load, relay
from ramp import decide

CUSTOMERS = ["1000100", "1000101"]


def setup(tmp: Path):
    mono.DB, svc.DB = str(tmp / "mono.db"), str(tmp / "new.db")
    mono.init(mono.DB)
    svc.init(svc.DB)
    gw.app.state.clients = {"legacy": httpx.AsyncClient(transport=httpx.ASGITransport(app=mono.app), base_url="http://legacy"),
                            "new": httpx.AsyncClient(transport=httpx.ASGITransport(app=svc.app), base_url="http://new")}
    gw.app.state.flags = {"read_percent": 0, "read_allow": ["paddy"], "writes_to": "legacy"}
    gw.app.state.stats = {"compared": 0, "match": 0, "mismatch": 0, "new_errors": 0, "legacy_ms": [], "new_ms": []}
    gw.app.state.diffs = []
    return TestClient(mono.app), TestClient(svc.app), TestClient(gw.app)


def golden(client) -> dict:
    return {c: client.get("/api/invoices", params={"customer": c}).json() for c in CUSTOMERS}


def traffic(g: TestClient, n: int = 240) -> None:
    for i in range(n):
        g.get("/api/invoices", params={"customer": CUSTOMERS[i % 2]}, headers={"X-User": f"user{i % 60:02d}"})


def run(tmp: Path) -> list[str]:
    log = []
    m, s, g = setup(tmp)
    say = lambda x: (log.append(x), print(x, flush=True))
    master = golden(m)
    say(f"1. golden master of the monolith's invoice reads: {sum(v['COUNT'] for v in master.values())} invoices, {len(master)} customers")
    n = initial_load(mono.DB, lambda body: s.post("/internal/apply", json=body))
    new = golden(s)
    say(f"2. initial load: {n} invoices copied; new service vs golden master: {sum(len(compare(master[c], new[c])) for c in CUSTOMERS)} differences")
    traffic(g)
    st = gw.app.state.stats
    pct, why = decide(st, 0, min_samples=200)
    say(f"3. shadow reads: {st['compared']} compared, {st['match']} match -> ramp: {why}")
    gw.app.state.flags["read_percent"] = pct
    g.post("/api/invoices/INV0091001/pay")
    stale = compare(m.get("/api/invoices", params={"customer": "1000100"}).json(), s.get("/api/invoices", params={"customer": "1000100"}).json())
    sent = relay(mono.DB, tmp / "fwd.cursor", lambda body: s.post("/internal/apply", json=body))
    say(f"4. pay INV0091001 through the gateway (writes -> legacy): before relay {len(stale)} differences; relay sent {sent}; after: "
        f"{len(compare(m.get('/api/invoices', params={'customer': '1000100'}).json(), s.get('/api/invoices', params={'customer': '1000100'}).json()))} differences")
    gw.app.state.flags["writes_to"] = "new"
    r = g.post("/api/invoices/INV0091007/pay")
    back = relay(svc.DB, tmp / "rev.cursor", lambda body: m.post("/internal/apply", json=body))
    say(f"5. CUTOVER: writes -> new service ({r.headers['X-Served-By']}); reverse relay sent {back}; monolith copy matches: "
        f"{golden(m) == {c: {**v, 'SOURCE': 'monolith'} for c, v in golden(s).items()}}")
    gw.app.state.flags["writes_to"] = "legacy"
    with connect(mono.DB) as c:                       # a new invoice is created in the monolith meanwhile
        c.execute("INSERT INTO invoices VALUES ('INV0091020','0001000101',430000,77400,'20261215','O')")
        outbox(c, "invoice", "INV0091020", dict(c.execute("SELECT * FROM invoices WHERE INV_NO='INV0091020'").fetchone()))
    r = g.post("/api/invoices/INV0091020/pay")
    fwd = relay(mono.DB, tmp / "fwd.cursor", lambda body: s.post("/internal/apply", json=body))
    traffic(g, 60)
    say(f"6. ROLLBACK drill: writes -> legacy ({r.headers['X-Served-By']}), forward relay sent {fwd}; "
        f"reads still {gw.app.state.stats['match']}/{gw.app.state.stats['compared']} matching")
    return log


if __name__ == "__main__":
    run(Path(tempfile.mkdtemp()))
