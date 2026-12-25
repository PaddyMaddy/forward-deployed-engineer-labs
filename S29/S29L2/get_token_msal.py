"""Get a real access token from Microsoft Entra ID with MSAL (device code flow) and call the API.

Needs: an app registration for the API (expose scope Tickets.Read, requestedAccessTokenVersion 2) and a public
client registration (allow public client flows). Values from .env (see .env.example).

    python get_token_msal.py
"""
from __future__ import annotations

import os

import httpx
import msal
from dotenv import load_dotenv

load_dotenv()
tenant, client_id, api_id = os.environ["ENTRA_TENANT_ID"], os.environ["CLIENT_APP_ID"], os.environ["API_CLIENT_ID"]
app = msal.PublicClientApplication(client_id, authority=f"https://login.microsoftonline.com/{tenant}")
flow = app.initiate_device_flow(scopes=[f"api://{api_id}/Tickets.Read"])
print(flow["message"])                     # "To sign in, use a web browser to open https://microsoft.com/devicelogin ..."
result = app.acquire_token_by_device_flow(flow)
if "access_token" not in result:
    raise SystemExit(f"Sign-in failed: {result.get('error')}: {result.get('error_description')}")
r = httpx.get(os.getenv("API_URL", "http://127.0.0.1:8000") + "/me", headers={"Authorization": "Bearer " + result["access_token"]})
print(r.status_code, r.json())
