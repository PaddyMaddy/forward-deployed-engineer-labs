# Scoring an Application Portfolio and Planning Migration Waves: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match AWS Transform and Azure Catalyst (formerly Azure Migrate) as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Turn a list of applications into a defensible plan: scores, a strategy with a reason for each app, and waves that respect dependencies.

## What's inside
| Folder / file | What it is |
|---|---|
| `data/` | Sample application portfolio (PaddyMaddy) |
| `config/` | Scoring weights |
| `scoring.py` | Scoring, strategies, waves, workbook |
| `tests/` | Test import path |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Portfolio Assessment and the Migration Strategies" (portfolio assessment and the migration strategies)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the portfolio and the weights.
2. Run `python scoring.py`.
3. Open the workbook in `out/`.
4. Change a weight and compare.
5. Run `pytest -q`.

## Expected output
```
App    Name                               Value Health  TIME      Strategy
APP-01 Card Account Core (CardDemo)         5.0   1.25  Migrate   Refactor
APP-02 Nightly Transaction Posting          5.0   1.25  Migrate   Refactor
APP-03 Customer Self-Service Portal         4.0    1.0  Migrate   Replatform
APP-07 Identity Service                     4.0    4.0  Invest    Retain
APP-05 Branch Reporting                     3.0    1.0  Migrate   Repurchase
APP-08 Vendor Master Data                   3.0    1.0  Migrate   Replatform
APP-04 Invoice Approval Workflow            3.0   1.25  Migrate   Replatform
APP-09 Ticket Triage Bot                    2.5    4.0  Tolerate  Rehost
APP-11 Expense Claims                       2.0    1.0  Eliminate Repurchase
APP-12 Marketing Email                      1.5    1.0  Eliminate Retire
APP-06 HR Leave Tracker                     1.0    1.0  Eliminate Retire
APP-10 Fax Gateway                          1.0    1.0  Eliminate Retire
Wave 1: APP-09, APP-08, APP-05, APP-03
Wave 2: APP-11, APP-04
Refactor program (incremental, strangler fig): APP-01, APP-02
Retire after data-retention check: APP-06, APP-10, APP-12
written out/portfolio_assessment.xlsx
```

## Troubleshooting
- graphlib.CycleError -> Two applications depend on each other: move them in the same wave (merge them in the CSV as one group)
- Workbook locked -> Close it in Excel before running again

## Try it yourself
- Your task from the video: add a thirteenth application (a document archive on Windows Server 2016, value 2, health 3, 300 users, depending on the vendor master data). Predict its quadrant, strategy and wave, then run the scoring. Change the expected number in the workbook test from 12 to 13.
- Add a 'compliance deadline' column that forces an app into wave 1.
- Give Rehost apps their own capacity per wave.

## What this lab covers
Turn a list of applications into a defensible plan: scores, a strategy with a reason for each app, and waves that respect dependencies.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- SIM, needs an AWS account and discovered VMware servers
- SIM, needs an Azure subscription and discovered VMware servers

See `CHANGES.md` for what was corrected compared with the first version of these files.
