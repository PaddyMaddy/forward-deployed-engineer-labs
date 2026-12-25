# The Same Capability Through AWS Transform for Mainframe: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match AWS Transform and LangGraph as they looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Use an automated modernization service on the same capability and judge it with your own golden tests, not with its report.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project at the start of this lecture (= final of the previous lecture). Work in this folder. |
| `final/` | The project at the end of this lecture, with its tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "VSAM-Style Data to PostgreSQL, Strangler Routing and Parallel Run"
- An AWS account with AWS Transform access for the real job (optional)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Install GnuCOBOL 3.x: macOS `brew install gnucobol`; Debian/Ubuntu `sudo apt install gnucobol`; Windows: a GnuCOBOL 3.2 build for Windows or WSL (Ubuntu). Check with `cobc --version`.
5. No GnuCOBOL? Everything except the COBOL run still works: the tests compare against the recorded legacy output in tests/golden/.

## Steps (same order as the video)
1. Build the input package.
2. If you have AWS Transform access: create the job with job-objective.md and run it.
3. Run compare_impl.py; add the Transform build with --impl.
4. Fill the judgment table in docs/11.
5. Run `pytest -q`.

## Expected output
```
implementation    result       seconds  differences vs golden
legacy-cobol      IDENTICAL       0.00  0
python-rebuild    IDENTICAL       0.04  0
```

## Troubleshooting
- run tools/get_carddemo.py first -> The package is built from the downloaded CardDemo
- Your Transform build is DIFFERENT -> Read the field differences: rounding of interest (BR-1) is the first thing to check

## Try it yourself
- Write an adapter so the generated Java reads the DD_ variables.
- Ask Transform to reimagine the batch as an event-driven service and list what would change in the tests.

## What this lab covers
Use an automated modernization service on the same capability and judge it with your own golden tests, not with its report.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup (once)
2. Package
3. Upload (needs AWS; simulated in the video)
4. Compare
5. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Aws s3 cp to the job's input bucket
- The simulated AWS Transform web experience: workspace, mainframe job, job chat
- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
