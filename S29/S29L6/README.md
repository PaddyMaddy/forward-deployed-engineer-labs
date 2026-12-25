# Permission-Aware AI Access, Key Rotation and Audit Trails: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Microsoft Entra ID, Azure Key Vault and AWS Secrets Manager as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Keep an AI app from showing people what they are not allowed to see, and keep its keys and audit trail trustworthy.

## What's inside
| Folder / file | What it is |
|---|---|
| `data/` | Documents with group ACLs (sample) |
| `ai_access/` | Package marker |
| `keys/` | Package marker |
| `audit/` | Package marker |
| `demo.py` | The four-part walkthrough |
| `tests/` | Test import path |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "SSO with Microsoft Entra ID and JWT Validation", "Enterprise AI Security: RAG and Agent Permissions, Keys and Audit"
- RAG basics

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Run `python demo.py` and read each part.
2. Read the retriever, key store, secret store and audit code.
3. Run `pytest -q`.

## Expected output
```
== 1. The bug: retrieval without permissions
maddy  asks 'payroll salary': context ['HR-201', 'KB-102', 'SUP-301'] <- HR-201 leaks
== 2. Permission-aware retrieval
maddy  asks 'payroll salary': context ['SUP-301']
paddy  asks 'payroll salary': context ['KB-102', 'SUP-301']
maddy  asks 'vpn drops': context ['KB-101', 'SUP-301']
== 3. API key rotation with a 24 h overlap
issued key for reporting-job; stored as: {"key_id": "<8 hex>", "client": "reporting-job", "digest": "<sha256 first 12>...", "status": "active"}
after rotate: old key -> reporting-job | new key -> reporting-job
25 h later:   old key -> None | new key -> reporting-job
after revoke: new key -> None
== 4. Tamper-evident audit trail
verify: (True, None)
after editing line 2, verify: (False, 2)
```

## Troubleshooting
- Users with many groups get no groups claim -> Entra sends an overage indicator above 200 groups: read the groups from Microsoft Graph or use app roles
- Rotated secret not picked up -> Lower the cache TTL or restart; the cache keeps a value for ttl seconds

## Good to know
`verify()` finds an edited line and a line deleted from the middle. It cannot see that the last lines were cut off, so also keep the latest hash, or a copy, in write-once storage.

## Try it yourself
- Add a 'tenant' field to documents and filter by it too (see the lecture "A Secure Enterprise AI Portal with SSO, Roles and Tenants").
- Write the audit file to a second location and compare chains.

## What this lab covers
Keep an AI app from showing people what they are not allowed to see, and keep its keys and audit trail trustworthy.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- SIM, needs a Microsoft Entra tenant sign-in
- SIM, Azure Key Vault and AWS Secrets Manager need a paid cloud subscription and account sign-in

See `CHANGES.md` for what was corrected compared with the first version of these files.
