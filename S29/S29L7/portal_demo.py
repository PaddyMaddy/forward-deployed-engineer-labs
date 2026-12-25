"""Walk through the portal as four people and one service account (local token issuer, no tenant needed).

    python portal_demo.py
"""
from __future__ import annotations

import os
import tempfile
import threading

from fastapi.testclient import TestClient

from local_idp.dev_issuer import API_CLIENT_ID, DevIssuer, serve
from portal.auth import TokenValidator
from portal.main import TENANTS, app

ACME_TID = "2b4d6f80-1a3c-4e5f-8a9b-0c1d2e3f4a5b"
STRANGER_TID = "99999999-8888-7777-6666-555555555555"


def start():
    iss = DevIssuer()
    srv = serve(iss, 0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    jwks = f"http://127.0.0.1:{srv.server_port}/{iss.tenant}/discovery/v2.0/keys"
    # Multi-tenant API: accept the issuer of every onboarded tenant (Entra signs them all with the same keys).
    app.state.validator = MultiTenantValidator(jwks)
    os.environ.setdefault("AUDIT_FILE", os.path.join(tempfile.mkdtemp(), "portal-audit.jsonl"))
    return iss, srv


class MultiTenantValidator:
    def __init__(self, jwks: str):
        self.by_tid = {tid: TokenValidator(f"https://login.microsoftonline.com/{tid}/v2.0", API_CLIENT_ID, jwks, {tid})
                       for tid in TENANTS}

    def validate(self, token: str):
        import jwt
        from fastapi import HTTPException
        tid = jwt.decode(token, options={"verify_signature": False}).get("tid")   # only to pick the validator
        if tid not in self.by_tid:
            raise HTTPException(401, "tenant not onboarded")
        return self.by_tid[tid].validate(token)


def token(iss: DevIssuer, user: str, tid: str | None = None, **kw) -> str:
    tid = tid or iss.tenant
    return iss.mint(user=user, iss=f"https://login.microsoftonline.com/{tid}/v2.0", tid=tid, **kw)


def main() -> None:
    iss, srv = start()
    with TestClient(app) as c:
        people = {
            "paddy (finance, agent+admin)": token(iss, "paddy", scp="Portal.Ask", roles=["Portal.Agent", "Portal.Admin"], groups=["finance"]),
            "maddy (support)": token(iss, "maddy", scp="Portal.Ask", groups=["support"]),
            "acme.user (Acme tenant, finance)": token(iss, "acme.user", ACME_TID, scp="Portal.Ask", roles=["Portal.Agent"], groups=["finance"]),
            "stranger (tenant not onboarded)": token(iss, "stranger", STRANGER_TID, scp="Portal.Ask"),
        }
        for who, tok in people.items():
            h = {"Authorization": f"Bearer {tok}"}
            r = c.post("/ask", json={"question": "payroll export"}, headers=h)
            print(f"{who:<34} /ask payroll export -> {r.status_code} {r.json().get('sources', r.json().get('detail'))}")
            t = c.get("/tickets", headers=h)
            print(f"{'':<34} /tickets            -> {t.status_code} {[x['id'] for x in t.json()] if t.status_code == 200 else t.json()['detail']}")
        raw = app.state.keys.issue("reporting-job")
        print("service account /reports/counts ->", c.get("/reports/counts", headers={"X-API-Key": raw}).json())
        print("wrong key                       ->", c.get("/reports/counts", headers={"X-API-Key": "pmk_0000_x"}).status_code)
        print("admin /admin/audit              ->", c.get("/admin/audit", headers={"Authorization": f"Bearer {people['paddy (finance, agent+admin)']}"}).json())
    srv.shutdown()


if __name__ == "__main__":
    main()
