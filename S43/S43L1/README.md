# Engagement Brief and Discovery with the Card-Operations Team: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match CardDemo, coding agents as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Start a modernization engagement like an FDE: a brief with measurable goals, a discovery plan, notes where every fact has a source, and a first look at the real code.

## What's inside
| Folder / file | What it is |
|---|---|
| `final/` | The project at the end of this lecture, with its tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- Discovery and scoping practice
- Git and Python 3.13

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the brief and the discovery plan.
2. Download CardDemo with `tools/get_carddemo.py`.
3. Scan it with `tools/quick_scan.py`.
4. Try the discovery prompts with your coding agent and check every answer against the files.
5. Read the discovery notes and RACI; write your own for a system you know.
6. Run `pytest -q`.

## Expected output
```
kind                     files   lines
Copybook                    62   10651
JCL job                     46    2932
COBOL program               44   30175
BMS map (CICS screen)       21    5756
other                       20       0
Data file (dataset)         12       0
Control card                 8     253
...
total (code)               208   51191
```

## Troubleshooting
- Download blocked by a proxy -> Download the zip in a browser from the CardDemo repository and unzip it into vendor/carddemo
- Different counts -> You used --ref main: the repository changed; the pinned commit gives the numbers above

## Try it yourself
- Add a column for the number of EXEC CICS statements to quick_scan.py.
- Write two more discovery questions for the risk and compliance interview.

## What this lab covers
Start a modernization engagement like an FDE: a brief with measurable goals, a discovery plan, notes where every fact has a source, and a first look at the real code.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Fetch and scan CardDemo
3. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
