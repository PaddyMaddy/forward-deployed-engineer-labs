# A Next.js Chat UI with Sources, SSO and Tenant Filters: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match pgvector, FastAPI, Next.js; Entra ID, RAGAS, Langfuse, Grafana as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Secure a RAG copilot end to end: Entra ID sign-in in a Next.js UI, strict access-token validation in the API, and Entra groups mapped to document permissions.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project from the lecture "Ingesting Policies with ACLs, Hybrid Retrieval, Citations, Abstention" (backend only). Work here. |
| `final/backend/app/auth.py` | Entra ID token validation |
| `final/config/tenants.json` | Onboarded tenants and group mapping (sample IDs) |
| `final/frontend/` | The Next.js 16 chat UI (no node_modules: run npm install) |
| `final/backend/tests/` | 18 tests, including every token failure case |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Ingesting Policies with ACLs, Hybrid Retrieval, Citations, Abstention" (this lecture starts from its final/)
- Identity: OAuth 2.0 / OIDC, Entra ID
- For the live sign-in: an Entra ID tenant where you can register two apps

## Setup
1. Backend: in `final/backend`, `uv venv`, activate, `uv pip install -r requirements.txt`.
2. Frontend: Node.js 22 LTS; in `final/frontend`, `npm install`; copy `.env.example` to `.env.local`.
3. Without an Entra tenant use dev mode: `AUTH_MODE=dev` for the API and `NEXT_PUBLIC_AUTH_MODE=dev` for the UI.

## Steps (same order as the video)
1. Register the API and the SPA in Entra ID (or skip and use dev mode).
2. Read auth.py and run the token tests.
3. Start the API, then the UI.
4. Sign in, ask a question, open the sources.
5. Use the filter chips.
6. Sign in as an HR user and ask the salary-band question.

## Expected output
```
$ pytest -q
..................  [100%]
18 passed

POST /ask without a token -> 401 {"detail": "bearer token required"}
POST /ask as Paddy (all-staff), 'pay range for band L4' -> abstained: true
POST /ask as Maddy (all-staff, hr) -> citations[0].doc_id = POL-HR-004
```

## Troubleshooting
- 401 'issuer does not match the token's tenant' -> Your API app issues v1 tokens: set requestedAccessTokenVersion to 2 in its manifest
- 403 'missing scope Copilot.Ask' -> The SPA asked for the wrong scope: NEXT_PUBLIC_API_SCOPE must be api://knowledge-copilot/Copilot.Ask
- 403 'group overage' -> The user is in too many groups for the token: use app roles, or resolve groups with Microsoft Graph
- CORS error in the browser -> Set FRONTEND_ORIGIN to the exact UI origin (scheme, host and port)

## Try it yourself
- Replace groups with app roles (roles claim) for HR and Finance and update the mapping.
- Add a third tenant to tenants.json and a policy for it.

## What this lab covers
Secure a RAG copilot end to end: Entra ID sign-in in a Next.js UI, strict access-token validation in the API, and Entra groups mapped to document permissions.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Backend
2. Frontend (Node.js 22 LTS or later)
3. Entra sign-in (with your tenant)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Licence: needs a live Microsoft Entra tenant with the right to register apps
- Licence: Entra app registration (Expose an API, scope)
- Licence: Entra token configuration and manifest
- Licence: Entra registration of the UI app
- Licence: Entra API permissions and admin consent
- Licence: the chat app needs a sign-in through a live Entra tenant
- Licence: Microsoft sign-in as paddy@paddymaddy.com
- Licence: the signed-in chat (tenant badge, chips)

See `CHANGES.md` for what was corrected compared with the first version of these files.
