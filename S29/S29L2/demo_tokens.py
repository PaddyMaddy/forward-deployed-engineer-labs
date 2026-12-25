"""Try ten tokens against the API and see which ones get in, and why the others do not.

    python demo_tokens.py        (starts the local issuer on a free port; no Entra tenant needed)
"""
from __future__ import annotations

import threading
import time

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

from api.auth import TokenValidator
from api.main import app
from local_idp.dev_issuer import API_CLIENT_ID, DevIssuer, serve

GRAPH_AUD = "00000003-0000-0000-c000-000000000000"     # a token meant for Microsoft Graph, not for our API


def setup():
    iss = DevIssuer()
    srv = serve(iss, 0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    jwks = f"http://127.0.0.1:{srv.server_port}/{iss.tenant}/discovery/v2.0/keys"
    app.state.validator = TokenValidator(iss.issuer, API_CLIENT_ID, jwks, allowed_tenants={iss.tenant})
    return iss, srv


def cases(iss: DevIssuer) -> list[tuple[str, str, str | None]]:
    other_tid = "11111111-2222-3333-4444-555555555555"
    # Entra ID signs tokens for every tenant with the same keys: only the issuer / tid check stops a foreign tenant.
    other = iss.mint(iss=f"https://login.microsoftonline.com/{other_tid}/v2.0", tid=other_tid)
    attacker = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    forged = jwt.encode(jwt.decode(iss.mint(), options={"verify_signature": False}), attacker, algorithm="RS256", headers={"kid": iss.kid})
    unsigned = jwt.encode(jwt.decode(iss.mint(), options={"verify_signature": False}), None, algorithm="none")
    return [("valid token, scope Tickets.Read", "/tickets", iss.mint()),
            ("no token", "/tickets", None),
            ("expired token", "/tickets", iss.mint(iat=int(time.time()) - 7200, nbf=int(time.time()) - 7200, exp=int(time.time()) - 3600)),
            ("token for Microsoft Graph (wrong aud)", "/tickets", iss.mint(aud=GRAPH_AUD)),
            ("token from another tenant", "/tickets", other),
            ("alg=none, unsigned", "/tickets", unsigned),
            ("signed with an attacker's key", "/tickets", forged),
            ("valid token, no Tickets.Read scope", "/tickets", iss.mint(scp="User.Read")),
            ("app role Tickets.Admin", "/admin/audit", iss.mint(roles=["Tickets.Admin"])),
            ("no app role", "/admin/audit", iss.mint())]


def main() -> None:
    iss, srv = setup()
    client = TestClient(app)
    for name, path, tok in cases(iss):
        r = client.get(path, headers={"Authorization": f"Bearer {tok}"} if tok else {})
        detail = r.json().get("detail", "") if r.status_code != 200 else "OK"
        print(f"{name:<40} {path:<13} {r.status_code}  {detail}")
    srv.shutdown()


if __name__ == "__main__":
    main()
