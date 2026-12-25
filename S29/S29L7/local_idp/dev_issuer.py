"""A local stand-in for Microsoft Entra ID's token signing, for tests and offline practice.

It makes an RSA key pair at start-up (nothing secret is stored on disk), publishes the public key as a JWKS, and
mints access tokens shaped like Entra ID v2.0 tokens: iss https://login.microsoftonline.com/<tenant>/v2.0,
aud = the API's application (client) ID, tid, oid, scp (delegated scopes, space separated), roles (app roles), ver 2.0.
Real tokens come from Entra ID (MSAL); this issuer exists so the validation code can be tested end to end.

Run:  python -m local_idp.dev_issuer --port 8400    (JWKS at /discovery/v2.0/keys)
"""
from __future__ import annotations

import json
import sys
import time
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt.algorithms import RSAAlgorithm

TENANT = "8f2d3c1a-5b6e-4d7f-9a0b-1c2d3e4f5a6b"           # sample tenant id (PaddyMaddy)
API_CLIENT_ID = "6e0c4a2b-9d8f-4e1a-b3c5-7a9b1c3d5e7f"    # sample application (client) id of the Tickets API


class DevIssuer:
    def __init__(self, tenant: str = TENANT, kid: str | None = None):
        self.tenant = tenant
        self.kid = kid or uuid.uuid4().hex[:16]
        self.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.issuer = f"https://login.microsoftonline.com/{tenant}/v2.0"

    def jwks(self) -> dict:
        pub = json.loads(RSAAlgorithm.to_jwk(self.key.public_key()))
        return {"keys": [{**pub, "kid": self.kid, "use": "sig", "alg": "RS256"}]}

    def mint(self, *, user: str = "paddy", scp: str = "Tickets.Read", roles: list[str] | None = None,
             aud: str = API_CLIENT_ID, lifetime: int = 3600, **extra) -> str:
        now = int(time.time())
        claims = {"iss": self.issuer, "aud": aud, "tid": self.tenant, "oid": str(uuid.uuid5(uuid.NAMESPACE_DNS, user)),
                  "preferred_username": f"{user}@paddymaddy.com", "name": user.capitalize(), "scp": scp,
                  "roles": roles or [], "azp": "c3b1a2d4-0e9f-4a8b-8c7d-6e5f4a3b2c1d", "ver": "2.0",
                  "iat": now, "nbf": now, "exp": now + lifetime, **extra}
        return jwt.encode(claims, self.key, algorithm="RS256", headers={"kid": self.kid})


def serve(issuer: DevIssuer, port: int) -> HTTPServer:
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.endswith("/discovery/v2.0/keys"):
                body = json.dumps(issuer.jwks()).encode()
            elif self.path.endswith("/.well-known/openid-configuration"):
                base = f"http://127.0.0.1:{port}/{issuer.tenant}"
                body = json.dumps({"issuer": issuer.issuer, "jwks_uri": f"{base}/discovery/v2.0/keys",
                                   "id_token_signing_alg_values_supported": ["RS256"]}).encode()
            else:
                self.send_response(404); self.end_headers(); return
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    return HTTPServer(("127.0.0.1", port), H)


if __name__ == "__main__":
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8400
    iss = DevIssuer()
    print(f"JWKS: http://127.0.0.1:{port}/{iss.tenant}/discovery/v2.0/keys", flush=True)
    print("Sample token for Paddy (Tickets.Read):", iss.mint(), flush=True)
    serve(iss, port).serve_forever()
