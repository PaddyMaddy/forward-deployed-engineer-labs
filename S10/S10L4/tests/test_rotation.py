import httpx

import partner_api
from partner_client import PartnerClient

ADMIN = {"X-Admin-Token": "sample-admin-practice"}


def token(server, secret):
    return httpx.post(server + "/oauth/token", data={"grant_type": "client_credentials", "client_id": partner_api.CLIENT_ID, "client_secret": secret})


def test_both_secrets_work_during_the_overlap_then_old_is_revoked(server):
    new = httpx.post(f"{server}/admin/clients/{partner_api.CLIENT_ID}/secrets", headers=ADMIN).json()
    assert token(server, "sample-secret-v1").status_code == 200 and token(server, new["client_secret"]).status_code == 200
    httpx.delete(f"{server}/admin/clients/{partner_api.CLIENT_ID}/secrets/sec_1", headers=ADMIN)
    assert token(server, "sample-secret-v1").status_code == 401


def test_a_running_sync_survives_rotation(server, store):
    c = PartnerClient(server, store, sleep=lambda s: None)
    it = c.iter_customers(limit=5)
    first = [next(it) for _ in range(5)]                         # page 1 done with the old secret's token
    new = httpx.post(f"{server}/admin/clients/{partner_api.CLIENT_ID}/secrets", headers=ADMIN).json()
    store.write({**store.read(), "client_secret": new["client_secret"], "secret_id": new["secret_id"]})
    httpx.delete(f"{server}/admin/clients/{partner_api.CLIENT_ID}/secrets/sec_1", headers=ADMIN)   # old token now refused
    rest = list(it)
    assert len(first + rest) == 23                               # 401 -> re-read store -> new token -> carry on


def test_expired_token_is_refreshed(server, store):
    partner_api.TOKEN_TTL["seconds"] = 1
    c = PartnerClient(server, store, sleep=lambda s: None)
    c.get("/v2/customers", limit=1)
    c._exp = 0                                                   # pretend the cached token is past its expiry
    assert c.get("/v2/customers", limit=1).status_code == 200
