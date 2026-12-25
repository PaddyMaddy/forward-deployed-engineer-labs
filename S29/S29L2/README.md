# SSO with Microsoft Entra ID and JWT Validation: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Microsoft Entra ID and Okta as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Validate SSO access tokens the right way and see each attack fail for the right reason.

## What's inside
| Folder / file | What it is |
|---|---|
| `api/` | The protected API and the token validation |
| `local_idp/` | A local issuer that mints Entra-shaped tokens for tests |
| `demo_tokens.py` | Ten token cases |
| `get_token_msal.py` | Real sign-in with MSAL |
| `config/` | App registration manifest excerpt |
| `tests/` | Tests |
| `.env.example` | Tenant placeholders |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Authentication for Enterprise Apps: OAuth2, OIDC, SAML and SSO" (OAuth2 / OIDC concepts)
- Optional: a Microsoft Entra tenant where you can register apps

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read `api/auth.py`.
2. Run `python demo_tokens.py` and explain each line.
3. Run `pytest -q`.
4. Optional: register the two apps in your tenant, fill `.env`, run the API and `get_token_msal.py`.

## Expected output
```
valid token, scope Tickets.Read          /tickets      200  OK
no token                                 /tickets      401  missing bearer token
expired token                            /tickets      401  token expired
token for Microsoft Graph (wrong aud)    /tickets      401  invalid token: InvalidAudienceError
token from another tenant                /tickets      401  invalid token: InvalidIssuerError
alg=none, unsigned                       /tickets      401  invalid token: PyJWKClientError
signed with an attacker's key            /tickets      401  invalid token: InvalidSignatureError
valid token, no Tickets.Read scope       /tickets      403  missing scope Tickets.Read
app role Tickets.Admin                   /admin/audit  200  OK
no app role                              /admin/audit  403  missing app role Tickets.Admin
```

## Troubleshooting
- IDX / InvalidAudienceError with a real token -> For v2.0 tokens aud is the API's client id; set requestedAccessTokenVersion to 2 and request api://<id>/Tickets.Read
- Signature fails after a key rollover -> Do not pin keys: let PyJWKClient fetch the JWKS by kid (it caches and refreshes)
- Okta tokens rejected -> Set TOKEN_ISSUER and JWKS_URL to your Okta authorization server and use its audience (api://default)

## Try it yourself
- Your task from the video: add an endpoint that closes a ticket, protected by a new scope `Tickets.Write`, with a new token case and tests for a token that has only `Tickets.Read`. Then set the leeway to zero and test a token that expired ten seconds ago.
- Add a check that rejects tokens older than 15 minutes for the admin endpoint (iat).
- Switch the validator to your Okta Integrator Free org.

## What this lab covers
Validate SSO access tokens the right way and see each attack fail for the right reason.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Local (no tenant)
2. Real tenant

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- SIM, needs a Microsoft Entra tenant sign-in with the right to register apps

See `CHANGES.md` for what was corrected compared with the first version of these files.
