# Pagination, Rate Limits, Contract Tests and Credential Rotation: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Python, Postman, pytest as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Call a third-party API like a professional: tokens that refresh themselves, every page read exactly once, rate limits respected, contract tests that catch breaking changes, and secrets rotated without downtime.

## What's inside
| Folder / file | What it is |
|---|---|
| `partner_api.py` | A local mock of a partner's API (sample data) to practise against |
| `partner_client.py` | The client you would ship |
| `sync_customers.py, rotate_credentials.py` | The two scripts run in the video |
| `contracts/` | JSON Schemas of what our code relies on |
| `postman/` | Postman collection and environment |
| `secrets/` | Credential store template (the real partner.json is git-ignored) |
| `data/` | Sample customers |
| `tests/` | 12 tests (they start the mock on port 9311) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "A Webhook Receiver with Idempotency Keys, Backoff and a DLQ"
- Optional: Postman desktop app (free account) and Node.js 22+ for Newman

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Copy `secrets/partner.example.json` to `secrets/partner.json`.
5. Optional: install the Postman desktop app, or Node.js 22+ to run the collection with Newman.

## Steps (same order as the video)
1. Start the mock partner API.
2. Import the collection and environment in Postman and send the requests (or run them with Newman).
3. Read `partner_client.py`.
4. Run `sync_customers.py --limit 4` and look at the 429 wait.
5. Read the contract schemas and tests.
6. Rotate the credentials, check the old secret fails and the sync still works.
7. Run `pytest -q`.

## Expected output
```
$ python sync_customers.py --limit 4
customers: 23 (unique 23) first cus_0001 last cus_0023
HTTP calls: 7, 429 waits: 1 [1.06]
took 1.1s

$ python rotate_credentials.py --old-secret-id sec_1
1. created sec_2 at the partner; active secrets: ['sec_1', 'sec_2']
2. secret store updated (atomic write)
3. new secret verified: token issued, expires_in=300
4. revoked sec_1; active secrets: ['sec_2']

$ npx newman run ...
|              requests |                5 |               0 |
|            assertions |                6 |               0 |

$ pytest -q
12 passed
```

## Troubleshooting
- 422 from /oauth/token -> The token request must be form-encoded (`-d` in curl, `data=` in httpx), not JSON
- RuntimeError: Form data requires python-multipart -> `uv pip install python-multipart` (in requirements.txt)
- Every call is 401 after rotation -> Your partner.json still has the revoked secret: run rotate_credentials.py again or copy the new secret in
- The 429 count differs from the video -> It depends on how fast your PC sends requests; what matters is that all 23 customers arrive once

## Try it yourself
- Add an offset-pagination reader for v1 and show how inserts during a run cause skipped or duplicated rows (why cursors exist).
- Store the credentials in AWS Secrets Manager (see the lecture "EC2, S3, RDS, IAM, Secrets Manager and SQS for an AI Service") and make CredentialStore read from it.
- Add a monitor that fails when the Sunset date is less than 90 days away.

## What this lab covers
Call a third-party API like a professional: tokens that refresh themselves, every page read exactly once, rate limits respected, contract tests that catch breaking changes, and secrets rotated without downtime.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Mock partner API (terminal 1)
3. Postman collection from the command line (needs Node.js)
4. Client (terminal 2)
5. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Postman desktop (import, run, Headers tab) needs a signed-in Postman account, none is registered for this course

See `CHANGES.md` for what was corrected compared with the first version of these files.
