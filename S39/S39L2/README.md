# Integrating Customer Data, Identity and APIs into a Slice: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Engagement repo, cloud lab as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Prove value fast with a thin vertical slice that already uses the customer's identity model, data and interfaces, so enterprise blockers show up in week one.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `claimpilot-slice/app/` | The slice (API, auth, pipeline, adapters) |
| `claimpilot-slice/rules/` | Business rules from the TDD |
| `claimpilot-slice/lab/` | Stand-ins for Entra ID, PolicyAdmin and CoreClaims |
| `claimpilot-slice/data/` | Sample claims and policies |
| `claimpilot-slice/scripts/` | End-to-end run |
| `claimpilot-slice/tests/` | Tests |
| `claimpilot-slice/docs/` | Scope and enterprise constraints |
| `claimpilot-slice/.env.example` | Variable names only |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- LLD, TDD, rules
- The lecture "The Thin Vertical Slice: Proving Value Fast on Site"

## Setup
1. Open a terminal in the `claimpilot-slice` folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the slice scope.
2. Read the code in the order shown in the video.
3. Run `python scripts/run_slice.py`.
4. Run `pytest -q tests`.
5. Read the enterprise constraints.

## Expected output
```
$ cd claimpilot-slice && python scripts/run_slice.py
file                         route             status        CoreClaims no  reasons / failed rules
c01_clean.txt                straight_through  registered    RC2027000101   - 
c02_no_assignment.txt        deficiency        deficient     -              missing_documents ['BR-01']
c03_high_value.txt           review            needs_review  -              amount_threshold ['BR-10']
c04_ocr_noise.txt            review            needs_review  -              low_confidence ['BR-12']
c05_duplicate_fax.txt        review            needs_review  -              duplicate_suspected ['BR-09']
c06_group_policy.txt         review            needs_review  -              rule_failed ['BR-11']
c07_gross_amount.txt         review            needs_review  -              rule_failed ['BR-07']
c08_clean_austin.txt         straight_through  registered    RC2027000102   - 
replay of c01 with the same Idempotency-Key -> 202 {'status': 'registered', 'replayed': True}
open review tasks: 5 -> ['amount_threshold', 'duplicate_suspected', 'low_confidence', 'rule_failed', 'rule_failed']
ops_viewer tries to decide -> 403
reviewer rejects without a reason -> 400
dashboard: {"claims_routed": 8, "straight_through_rate": 0.25, "review_rate": 0.625, "deficiency_rate": 0.125, "registration_failures": 0}
$ cd claimpilot-slice && pytest -q tests
12 passed
```

## Troubleshooting
- 401 invalid token: ExpiredSignatureError -> Tokens from the mock IdP live one hour; run again
- ModuleNotFoundError: app -> Run from the claimpilot-slice folder

## Try it yourself
- Make CoreClaims fail 5 times (`mock_coreclaims.STATE['fail_next'] = 5`) and watch the claim go to review.
- Add the team_lead role to a token and call GET /review-tasks.

## What this lab covers
Prove value fast with a thin vertical slice that already uses the customer's identity model, data and interfaces, so enterprise blockers show up in week one.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run the slice
2. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Deploying to the insurer's own test subscription and tenant cannot be done
- Same simulated deployment: managed identity and Key Vault references in the insurer's tenant
- Same simulated deployment: private endpoints inside the insurer's virtual network
- Same simulated deployment: app registration and app roles in the insurer's tenant
- Same simulated deployment: requested access token version in the insurer's app registration manifest

See `CHANGES.md` for what was corrected compared with the first version of these files.
