# A One-Week Deployment Sprint with a Mid-Sprint Change: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Engagement repo, cloud lab, eval harness as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Absorb a mid-sprint requirement change during an on-site deployment week without breaking what works: analyze, trade, implement, test, evaluate, demo.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `brief/` | Week plan and CR-004 |
| `starter/claimpilot-slice/` | The slice at the start of the week |
| `final/claimpilot-slice/` | The slice after CR-004 |
| `final/docs/` | Demo notes |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Integrating Customer Data, Identity and APIs into a Slice", "Mid-Sprint Evals, Telemetry, Feedback and Production-Reality Tests"
- The lecture "Client Demos, Change Requests and Status Reports" (change requests)

## Setup
1. Open a terminal in the `claimpilot-slice` folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Use the same virtual environment for starter/ and final/.

## Steps (same order as the video)
1. Read the week plan and CR-004.
2. Write your impact analysis before coding.
3. Implement BR-16 in starter/ (rules, watch list, golden case).
4. Run tests and evals: no regression.
5. Compare with final/.

## Expected output
```
$ cd starter/claimpilot-slice; pytest -q tests
24 passed
$ cd final/claimpilot-slice; pytest -q tests
27 passed
$ cd final/claimpilot-slice; python evals/run_slice_evals.py
rule-extractor@1.1.0: field accuracy 100.0%, route accuracy 100.0%
GATE PASS
$ cd final/claimpilot-slice; python scripts/run_slice.py
file                         route             status        CoreClaims no  reasons / failed rules
c01_clean.txt                straight_through  registered    RC2027000101   - 
c02_no_assignment.txt        deficiency        deficient     -              missing_documents ['BR-01']
c03_high_value.txt           review            needs_review  -              amount_threshold ['BR-10']
c04_ocr_noise.txt            review            needs_review  -              low_confidence ['BR-12']
c05_duplicate_fax.txt        review            needs_review  -              duplicate_suspected ['BR-09']
c06_group_policy.txt         review            needs_review  -              rule_failed ['BR-11']
c07_gross_amount.txt         review            needs_review  -              rule_failed ['BR-07']
c08_clean_austin.txt         straight_through  registered    RC2027000102   - 
c09_watchlist_hospital.txt   review            needs_review  -              watchlist_hospital ['BR-16']
replay of c01 with the same Idempotency-Key -> 202 {'status': 'registered', 'replayed': True}
open review tasks: 6 -> ['amount_threshold', 'duplicate_suspected', 'low_confidence', 'rule_failed', 'rule_failed', 'watchlist_hospital']
ops_viewer tries to decide -> 403
reviewer rejects without a reason -> 400
dashboard: {"claims_routed": 9, "straight_through_rate": 0.222, "review_rate": 0.667, "deficiency_rate": 0.111, "registration_failures": 0}
```

## Troubleshooting
- All routes changed after your edit -> Check route precedence and that BR-16 passes when the hospital is not on the list

## Try it yourself
- Make the watch-list reason show as 'compliance check' to reviewers (CP-36).
- Load the watch list from a URL with a cache instead of a file.

## What this lab covers
Absorb a mid-sprint requirement change during an on-site deployment week without breaking what works: analyze, trade, implement, test, evaluate, demo.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Work in the starter
2. Check the reference answer

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- 16:30 approval meeting with the insurer's process owner: a live meeting with people of a fictional insurer cannot be staged
- Pull request with two required checks needs a GitHub organization with branch protection
- Second-engineer review of the rules diff and merge on GitHub: same reason (no GitHub organization or second account in the lab)
- Note from Maddy to the insurer's compliance officer: needs a live mailbox and that (fictional) person
- Friday demo to the insurer: simulated session with sample people and sample figures
- Friday retrospective: simulated session

See `CHANGES.md` for what was corrected compared with the first version of these files.
