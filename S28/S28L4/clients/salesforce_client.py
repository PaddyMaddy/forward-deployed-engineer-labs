"""Salesforce REST API client: OAuth 2.0 client credentials flow (External Client App), SOQL query, create, update.

Real org:  login_url = https://<your-domain>.my.salesforce.com   (client credentials need your My Domain URL)
Local:     login_url = http://127.0.0.1:8083
"""
from __future__ import annotations

import httpx

API_VERSION = "68.0"   # Winter '27; pin a version for production integrations


class SalesforceClient:
    def __init__(self, login_url: str, client_id: str, client_secret: str, http: httpx.Client | None = None,
                 api_version: str = API_VERSION):
        self.login_url = login_url.rstrip("/")
        self.client_id, self.client_secret = client_id, client_secret
        self.http = http or httpx.Client(timeout=20)
        self.version = api_version
        self.token: str | None = None
        self.instance_url = self.login_url

    def connect(self) -> "SalesforceClient":
        r = self.http.post(f"{self.login_url}/services/oauth2/token",
                           data={"grant_type": "client_credentials", "client_id": self.client_id, "client_secret": self.client_secret})
        if r.status_code != 200:
            raise PermissionError(f"Token request failed: {r.json().get('error_description', r.text)}")
        body = r.json()
        self.token, self.instance_url = body["access_token"], body["instance_url"].rstrip("/")
        return self

    def _call(self, method: str, path: str, **kw) -> httpx.Response:
        if not self.token:
            self.connect()
        url = path if path.startswith("http") else f"{self.instance_url}{path}"
        r = self.http.request(method, url, headers={"Authorization": f"Bearer {self.token}"}, **kw)
        if r.status_code == 401:                      # token expired: get a new one once, then retry
            self.connect()
            r = self.http.request(method, url, headers={"Authorization": f"Bearer {self.token}"}, **kw)
        if r.status_code >= 400:
            err = r.json()[0] if isinstance(r.json(), list) else r.json()
            raise RuntimeError(f"{err.get('errorCode')}: {err.get('message')}")
        return r

    def versions(self) -> list[dict]:
        return self._call("GET", "/services/data/").json()

    def query(self, soql: str) -> list[dict]:
        out, body = [], self._call("GET", f"/services/data/v{self.version}/query", params={"q": soql}).json()
        out += body["records"]
        while not body.get("done", True):           # large results come in pages
            body = self._call("GET", body["nextRecordsUrl"]).json()
            out += body["records"]
        return out

    def create(self, sobject: str, fields: dict) -> str:
        return self._call("POST", f"/services/data/v{self.version}/sobjects/{sobject}", json=fields).json()["id"]

    def update(self, sobject: str, record_id: str, fields: dict) -> None:
        self._call("PATCH", f"/services/data/v{self.version}/sobjects/{sobject}/{record_id}", json=fields)
