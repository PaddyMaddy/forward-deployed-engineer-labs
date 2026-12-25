# Backlog, User Stories and Scrum Ceremonies in Jira: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Jira or GitHub Projects as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Turn requirements into a backlog that imports cleanly into Jira or GitHub Projects, and run a sprint with honest metrics.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `backlog/` | Backlog CSV |
| `github/` | GitHub CLI command generator |
| `ceremonies/` | Planning, stand-ups, review, retro |
| `data/` | Sprint export (sample data) |
| `reports/` | Generated sprint report |
| `tools/` | Backlog lint and sprint metrics |
| `test_backlog.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Writing a BRD for an AI Automation" (BRD with acceptance criteria)
- The lectures "Stakeholder Management: Users, Owners, IT, Security and Sponsors", "Talking to CXOs: Technical Debt as Business Risk"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Optional: a free Jira Cloud site (Scrum template) and/or a GitHub account with `gh auth login`.

## Steps (same order as the video)
1. Lint the backlog.
2. Import it into Jira (or run the gh commands for GitHub Projects).
3. Plan sprint 1 and start it.
4. Read the stand-ups, review and retro.
5. Run the sprint metrics.
6. Run `pytest -q`.

## Expected output
```
$ python tools/backlog_lint.py backlog/claimpilot_backlog.csv
  Ingestion and classification        4 stories  15 points
  Extraction and evals                5 stories  24 points
  Rules and registration              6 stories  27 points
  Review workbench and dashboard      4 stories  21 points
  Security and operations             3 stories  10 points
22 stories, 97 points: ready to import
$ python github/backlog_to_gh.py backlog/claimpilot_backlog.csv paddymaddy/claimpilot paddymaddy
gh project create --owner paddymaddy --title 'ClaimPilot delivery'
gh project field-create 1 --owner paddymaddy --name 'Story points' --data-type NUMBER
gh project field-create 1 --owner paddymaddy --name Epic --data-type SINGLE_SELECT --single-select-options 'Ingestion and classification,Extraction and evals,Rules and registration,Review workbench and dashboard,Security and operations'
gh label create claimpilot --repo paddymaddy/claimpilot --color 1D76DB --force
gh issue create --repo paddymaddy/claimpilot --title 'Ingest the claims mailbox through Graph delta' --body 'As an intake reviewer, I want every new claim email picked up within 5 minutes, so that no claim waits unseen in the mailbox.

Acceptance criteria:
- Given a new email with attachments When 5 minutes pass Then one claim exists with all documents (AC-01)

Epic: Ingestion and classification
Story points: 5' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Ingest mailroom uploads' --body 'As a mailroom clerk, I want scans I upload to be picked up like emails, so that mailed claims are not slower.

Acceptance criteria:
- Given a PDF in the upload folder When the poller runs Then a claim exists with channel mailroom_scan

Epic: Ingestion and classification
Story points: 3' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Store PDFs once with sha256' --body 'As an auditor, I want each document stored once with its hash, so that duplicates are visible and storage is clean.

Acceptance criteria:
- Given the same PDF twice in one claim When stored Then one document row exists

Epic: Ingestion and classification
Story points: 2' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Classify documents' --body 'As an intake reviewer, I want each document labeled by type, so that missing documents are found on day 0.

Acceptance criteria:
- Given an estimate statement When classified Then its type is estimate_statement (AC-02)

Epic: Ingestion and classification
Story points: 5' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Run OCR in the CMH tenant' --body 'As the CISO, I want OCR to run inside CMH'"'"'s Azure tenant, so that no document leaves the region.

Acceptance criteria:
- Given a scanned page When OCR runs Then text with layout is stored and no call leaves East US

Epic: Extraction and evals
Story points: 5' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Extract fields with prompt v3 and schema validation' --body 'As an intake reviewer, I want 38 fields filled with confidence and page, so that I stop retyping.

Acceptance criteria:
- Given a claim When extraction finishes Then every field has value or null, confidence and page (AC-03)
- Given invalid JSON When validated Then one retry then review

Epic: Extraction and evals
Story points: 8' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Escalate low-confidence claims to the second model' --body 'As the process owner, I want doubtful fields re-read by a stronger model once, so that fewer claims need people.

Acceptance criteria:
- Given a critical field below 0.90 When processed Then one escalation call is made

Epic: Extraction and evals
Story points: 3' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Run evals in CI with a release gate' --body 'As the lead FDE, I want every prompt or model change scored on the golden set, so that quality cannot drop silently.

Acceptance criteria:
- Given a prompt change When CI runs Then the gate passes or blocks the merge

Epic: Extraction and evals
Story points: 5' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Export the golden set from the labelling sheet' --body 'As the lead FDE, I want the 1,000 labeled claims as JSONL, so that evals use the same truth every time.

Acceptance criteria:
- Given the labelling sheet When exported Then golden.jsonl validates against the schema

Epic: Extraction and evals
Story points: 3' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Rules BR-01 to BR-07' --body 'As the process owner, I want the first seven business rules enforced in code, so that tacit rules are applied the same way every time.

Acceptance criteria:
- Given the 10 rule cases When the engine runs Then each route matches

Epic: Rules and registration
Story points: 5' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Rules BR-08 to BR-14' --body 'As the process owner, I want the remaining rules enforced, so that duplicates, thresholds and formats are checked.

Acceptance criteria:
- Given a duplicate claim When processed Then reason duplicate_suspected

Epic: Rules and registration
Story points: 5' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'PolicyAdmin adapter' --body 'As the rules engine, I want policy, member and coverage from PolicyAdmin, so that rules use live policy data.

Acceptance criteria:
- Given a policy number When looked up Then status, members and plan return within 10 s

Epic: Rules and registration
Story points: 3' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'CoreClaims registration with idempotency' --body 'As an intake reviewer, I want clean claims registered with no duplicates even on retry, so that I never key a claim twice.

Acceptance criteria:
- Given a timeout and a retry When registration completes Then exactly one CoreClaims claim exists (AC-13)

Epic: Rules and registration
Story points: 8' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'ServiceNow incident when retries are exhausted' --body 'As CMH IT, I want one incident per outage, updated on recovery, so that we are told once, not 500 times.

Acceptance criteria:
- Given CoreClaims down for 10 minutes When 20 claims fail Then one incident is open

Epic: Rules and registration
Story points: 3' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Review queue' --body 'As an intake reviewer, I want my open review tasks, oldest first, so that I work in the right order.

Acceptance criteria:
- Given 10 open tasks When I open the queue Then they are listed oldest first

Epic: Review workbench and dashboard
Story points: 3' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Field beside the page' --body 'As an intake reviewer, I want each doubtful field shown beside its page with the value highlighted, so that I check in seconds, not minutes.

Acceptance criteria:
- Given a low-confidence field When I open the claim Then the page is shown with the value highlighted (AC-07)

Epic: Review workbench and dashboard
Story points: 8' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Review decisions with If-Match' --body 'As an intake reviewer, I want to approve, correct, query or reject safely, so that two reviewers never overwrite each other.

Acceptance criteria:
- Given a stale ETag When I submit Then I get 412 and reload
- Given reject without reason When I submit Then it is refused (AC-08)

Epic: Review workbench and dashboard
Story points: 5' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Operations dashboard' --body 'As a team lead, I want volumes, straight-through rate and queue age, so that I move people before the backlog grows.

Acceptance criteria:
- Given 10 claims in review When I open the dashboard Then the oldest age is shown (AC-12)

Epic: Review workbench and dashboard
Story points: 5' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Entra ID sign-in and app roles' --body 'As the CISO, I want users to sign in with SSO and MFA and act only within their role, so that access is controlled and audited.

Acceptance criteria:
- Given an ops_viewer When they try to decide Then 403

Epic: Security and operations
Story points: 5' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Structured logs with personal data redacted' --body 'As the HIPAA Privacy Officer, I want no PHI in logs, so that we meet DR-07.

Acceptance criteria:
- Given a processed claim When logs are scanned Then no names, member IDs, SSNs or phone numbers appear

Epic: Security and operations
Story points: 3' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Kill switch to manual intake' --body 'As the process owner, I want to switch intake back to manual with one setting, so that we can roll back in minutes.

Acceptance criteria:
- Given the switch is manual When a claim arrives Then it goes to the manual queue (AC-15)

Epic: Security and operations
Story points: 2' --label claimpilot
gh issue create --repo paddymaddy/claimpilot --title 'Deficiency email from approved templates' --body 'As a billing office (sample), I want to hear on day 0 what is missing, so that my claim is not delayed.

Acceptance criteria:
- Given a claim without an itemized bill When processed Then template DEF-02 is sent the same day (AC-05)

Epic: Rules and registration
Story points: 3' --label claimpilot
# then add each issue to the project: gh project item-add 1 --owner paddymaddy --url <issue URL>
# 22 issues; review, then run these commands after `gh auth login`
$ python tools/sprint_metrics.py data/sprint1_export.csv data/sprint1.json reports/sprint1_report.md
# CP Sprint 1: sprint report (generated)

- Committed: 25 points; done of committed: 17 (68.0%)
- Velocity (all done, including stretch): 20 points
- Carried over: CP-11 Extract fields with prompt v3 and schema validation (8)
burndown actual: [25, 25, 23, 23, 23, 18, 18, 13, 13, 8, 8]
$ pytest -q
4 passed
```

## Troubleshooting
- Jira import: parent not found -> Parents must come before children in the file and use the Work item ID of a row in the same file
- Story points do not import -> Team-managed spaces use 'Story point estimate', company-managed use 'Story Points': map the column to the field your space has

## Good to know
Jira also has a new import experience. If you see it, switch back to the old one to follow the path in the video.

## Try it yourself
- Your task from the video: add a three-point story under the review workbench epic (a team lead filters the review queue by reason) with a Given, When, Then criterion. Run the lint until it says ready to import, then move the new row above its epic and watch the lint catch it.
- Split CP-11 into two stories of 5 and 3 points and lint again.
- Add sprint 2 to the export and compare velocities.

## What this lab covers
Turn requirements into a backlog that imports cleanly into Jira or GitHub Projects, and run a sprint with honest metrics.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Check the backlog
2. GitHub Projects (dry run)
3. Sprint metrics
4. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Jira CSV import (Settings > System > External System Import): the lab has no Jira site or Atlassian account
- Jira import mapping: no Jira site in the lab
- Jira import result (CP-1..CP-27): no Jira site in the lab
- Jira backlog, create and start CP Sprint 1: no Jira site in the lab
- Jira sprint report asterisk: no Jira site in the lab and no sprint history
- GitHub Projects board: the gh sign-in on the VMs lacks the project scope and the lab has no claimpilot repository
- GitHub Projects Iteration field: same (no project scope, no project)
- GitHub Projects Insights burn-up: needs a project with sprint history

See `CHANGES.md` for what was corrected compared with the first version of these files.
