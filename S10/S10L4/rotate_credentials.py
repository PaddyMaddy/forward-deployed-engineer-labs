"""Zero-downtime credential rotation: add a new secret, switch the store, prove it works, then revoke the old one.

python rotate_credentials.py --old-secret-id sec_1
Order matters: the partner accepts both secrets during the overlap, so running jobs never see a failure.
"""
from __future__ import annotations

import argparse
import os

import httpx

from partner_client import CredentialStore


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:9010")
    ap.add_argument("--old-secret-id", required=True)
    a = ap.parse_args()
    admin = {"X-Admin-Token": os.getenv("PARTNER_ADMIN_TOKEN", "sample-admin-practice")}
    store = CredentialStore()
    creds = store.read()
    with httpx.Client(base_url=a.base_url, timeout=10) as http:
        new = http.post(f"/admin/clients/{creds['client_id']}/secrets", headers=admin).json()
        print(f"1. created {new['secret_id']} at the partner; active secrets: {new['active_secrets']}")
        store.write({**creds, "client_secret": new["client_secret"], "secret_id": new["secret_id"]})
        print("2. secret store updated (atomic write)")
        r = http.post("/oauth/token", data={"grant_type": "client_credentials", "client_id": creds["client_id"], "client_secret": new["client_secret"]})
        r.raise_for_status()
        print(f"3. new secret verified: token issued, expires_in={r.json()['expires_in']}")
        done = http.delete(f"/admin/clients/{creds['client_id']}/secrets/{a.old_secret_id}", headers=admin).json()
        print(f"4. revoked {done['revoked']}; active secrets: {done['active_secrets']}")


if __name__ == "__main__":
    main()
