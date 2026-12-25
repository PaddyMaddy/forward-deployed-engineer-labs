# An Assessment Report with a Strategy per Application: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match AWS Transform and Azure Migrate as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Write an assessment report that is generated from data and evidence, so it can be checked and re-run.

## What's inside
| Folder / file | What it is |
|---|---|
| `get_carddemo.py` | Downloads CardDemo at a pinned commit |
| `archaeology/` | Package marker |
| `data/` | Sample application portfolio |
| `config/` | Scoring weights |
| `scoring.py` | Scoring and waves |
| `build_report.py` | Generates the assessment report |
| `tests/` | Test import path |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Scoring an Application Portfolio and Planning Migration Waves", "AI Code Archaeology: Call Graphs, Business Rules, Verified Docs", "Data Archaeology: Schemas, Copybooks and Batch Jobs"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Run `python get_carddemo.py`.

## Steps (same order as the video)
1. Run `python build_report.py --code carddemo/app`.
2. Read `out/assessment_report.md` (Markdown preview).
3. Change the portfolio and regenerate.
4. Run `pytest -q`.

## Expected output
```
# Application assessment: PaddyMaddy (sample portfolio)
...
- 12 applications: 3 Replatform, 3 Retire, 2 Refactor, 2 Repurchase, 1 Retain, 1 Rehost.
- 2 migration waves for the applications that move; the mainframe applications run as an incremental refactor program.
- Annual run cost in scope: USD 3,199,000; retiring 3 applications saves USD 49,000 a year.
...
## Evidence: mainframe code base (APP-01, APP-02)
- 44 COBOL programs (19 batch, 25 CICS; core application plus its optional extension modules), 30,088 source lines.
- 59 program-to-program links are table-driven (resolved by heuristic): confirm them with runtime traces before cutting anything out.
- Most shared copybooks (change them and many programs change): CSSETATY (40), COCOM01Y (21), COTTL01Y (21).
- Batch programs with the most business-rule candidates: CBTRN03C (13), CSUTLDTC (11), CBTRN02C (8), CBACT04C (6), CBTRN01C (6).
| POSTTRAN | CBTRN02C | ACCTFILE | updates | AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS |
```

## Troubleshooting
- No evidence section -> Pass --code carddemo/app after downloading CardDemo

## Try it yourself
- Your task from the video: build the list of applications whose support has ended from the portfolio file, and add a section that lists every heuristic call edge as a question for the operations team. Then run the report and the tests again.
- Add a cost-of-delay column and sort waves by it.
- Add a section per wave with its risks.

## What this lab covers
Write an assessment report that is generated from data and evidence, so it can be checked and re-run.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Get the source
2. Build the report
3. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
