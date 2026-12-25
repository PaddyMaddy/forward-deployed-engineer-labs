# Managing Environments and Tracking Cloud Costs: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match AWS Cost Explorer, Azure Cost Management as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Make cloud costs visible per environment and act on them: reports with flags, budgets with alerts, and switching off what nobody uses at night.

## What's inside
| Folder / file | What it is |
|---|---|
| `cost_report.py` | Weekly report from Cost Explorer and an Azure export |
| `budgets.py` | Budgets per environment |
| `office_hours.py` | Out-of-hours stop/start |
| `seed_sample_costs.py, data/` | Sample costs for practice (numbers are made up) |
| `commands/` | Azure and Google Cloud equivalents (`budget.bicep` declares the Azure budget) |
| `tests/` | 4 tests (moto) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Core Cloud Services and Dev, Test and Prod Environments" (tags and environments)
- For real numbers: an AWS account with the Environment tag activated as a cost allocation tag (data appears up to 24 hours later)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Practice with moto_server (COMMANDS.md). On a real account, activate the Environment tag under Billing > Cost allocation tags first.

## Steps (same order as the video)
1. Activate the cost allocation tag (real account).
2. Seed the sample costs into moto.
3. Run the cost report and read the flags.
4. Create the budgets.
5. Run office_hours.py for an evening and a morning.
6. Run the tests.

## Expected output
```
Cost report, weeks 2026-11-16 to 2026-11-23 (USD)

environment    last week   this week   change  flags
dev                 6.86        7.62      11%
prod              209.28      285.55      36%  SPIKE (>30%), ON TRACK TO EXCEED $1200/month
test               11.55       31.15     170%  SPIKE (>30%)
untagged            0.00        8.75      new  UNTAGGED SPEND

Top services this week:
  aws:Amazon Bedrock                              130.20
  aws:Amazon Elastic Compute Cloud - Compute       95.62
  aws:Amazon Relational Database Service           94.50
  azure:Azure OpenAI                                9.00
  aws:Amazon Simple Storage Service                 2.94

paddymaddy-dev-monthly            50 USD  alerts: forecasted > 80%, actual > 100%
paddymaddy-test-monthly          150 USD  alerts: forecasted > 80%, actual > 100%
paddymaddy-prod-monthly         1200 USD  alerts: forecasted > 80%, actual > 100%

{'started': [], 'stopped': ['i-...', 'i-...']}
{'started': ['i-...', 'i-...'], 'stopped': []}
$ pytest -q
4 passed
```

## Troubleshooting
- Groups come back with keys like 'Environment$' -> That is spend without the tag (shown as 'untagged'); tag the resources and remember tags are not applied backwards
- Cost Explorer returns nothing for a new tag -> Activate it as a cost allocation tag; data appears within 24 hours and only from that day on
- A surprise bill for API calls -> Each Cost Explorer API request costs USD 0.01: run reports daily, not in a loop
- The Azure budget deployment refuses the start date -> It must be the first day of a month: change `startDate` in `commands/budget.bicep`

## Try it yourself
- Add AWS Cost Anomaly Detection with a monitor per Environment tag.
- Post the weekly report to a chat channel from a scheduled job.
- Add a 'cost per 1,000 requests' line using your API's request count.

## What this lab covers
Make cloud costs visible per environment and act on them: reports with flags, budgets with alerts, and switching off what nobody uses at night.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Terminal 1: local AWS
3. Terminal 2
4. Real AWS (Cost Explorer calls cost USD 0.01 each)
5. Azure and Google Cloud

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Billing > Cost allocation tags > Activate: changes billing settings of the real lab account (not repeatable: an activated tag stays active) and the tag list needs tagged...
- Cost Explorer with two weeks of dev / test / prod spend and a Bedrock rise: the lab account has no such bills
- Budgets console for paddymaddy-prod-monthly: the budget exists only in moto
- Azure budget (Bicep, az deployment sub create) and gcloud billing budgets create: need an Azure subscription and a Google Cloud billing account with sign-ins

See `CHANGES.md` for what was corrected compared with the first version of these files.
