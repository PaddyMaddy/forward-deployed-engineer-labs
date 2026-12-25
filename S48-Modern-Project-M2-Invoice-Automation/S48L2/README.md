# A Human Verification Screen and the SAP Lookup and Simulated Posting: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Document AI, Pydantic, Next.js and the read-only SAP sandbox as they looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Put a human verification step and an ERP integration around document AI: a review queue, a verification screen, SAP lookups, a three-way match and a posting with the OData CSRF handshake.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project from the lecture "OCR, Layout Extraction, Confidence Scores and Invoice Validation". Work here. |
| `final/sap_mock/` | Local mock of four SAP S/4HANA OData services |
| `final/app/api.py` | Review queue API |
| `final/app/sap_client.py` | SAP client and three-way match |
| `final/ui/` | Next.js verification screen (run npm install) |
| `final/tests/` | 14 tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "OCR, Layout Extraction, Confidence Scores and Invoice Validation" (starts from its final/)
- REST/OData, the lecture "A Next.js Chat UI with Sources, SSO and Tenant Filters" (SSO; the reviewer comes from it in production)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Run `python scripts/make_samples.py`.
5. For the UI: Node.js 22 LTS, then `npm install` in `ui/`.

## Steps (same order as the video)
1. Look at the SAP APIs on the Business Accelerator Hub (optional sandbox key).
2. Start the SAP mock and query a supplier.
3. Build the SAP client and the three-way match.
4. Build the queue API; upload the clean invoice (touchless posting).
5. Upload the scan, review it in the UI, correct, approve.
6. Run the tests.

## Expected output
```
$ curl -F file=@data/invoices/INV-2026-0418.pdf localhost:8000/invoices
... "status":"posted" ... "sap_document":"5105600101/2026" ... "reviewer":"touchless"
$ pytest -q
14 passed
```

## Troubleshooting
- 403 'CSRF token validation failed' -> Fetch a token first (GET the service root with x-csrf-token: Fetch) and send it on the POST in the same session
- 409 'three-way match failed' -> Read the issues: PRICE_VARIANCE goes to the buyer, QTY_OVER_GR to receiving
- The PDF frame is blank in the UI -> The API must be on NEXT_PUBLIC_API_URL and allow the UI origin (FRONTEND_ORIGIN)

## Try it yourself
- Block supplier 100045 in the mock (PostingIsBlocked) and watch the match stop the posting.
- Add a 'reviewed by two people' rule for totals above USD 10,000.

## What this lab covers
Put a human verification step and an ERP integration around document AI: a review queue, a verification screen, SAP lookups, a three-way match and a posting with the OData CSRF handshake.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Run the SAP mock and the API (two terminals)
3. Try it
4. Review UI
5. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- SAP Business Accelerator Hub Try Out needs a personal SAP API key (APIKey header) that the lab does not hold (never typed or shown)
- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
