# An Architecture Talk and a Client Impact Demo: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Slides, demo app as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Present an engagement two ways: an architecture talk for engineers and an impact demo for the client, with numbers anyone can trace.

## What's inside
| Folder / file | What it is |
|---|---|
| `talk/` | Slides (Marp Markdown) and speaker notes |
| `demo/` | Impact calculator, assumptions with sources, demo runbook, tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The capstone
- The lecture "Presenting Like an FDE: Technical and Client Presentations" (presenting like an FDE)

## Setup
1. Install the Marp for VS Code extension (or use `npx @marp-team/marp-cli`).
2. Python 3.13 for the calculator; `pip install -r requirements.txt` for the tests.

## Steps (same order as the video)
1. Rehearse the talk with the notes and a timer.
2. Run the impact calculator.
3. Change an assumption and explain the effect.
4. Rehearse the demo runbook including the fallback.

## Expected output
```
net_benefit_usd_per_month    $265,372
payback_months               4.5
```

## Troubleshooting
- Marp shows plain Markdown -> The front matter must start with marp: true

## Try it yourself
- Replace the sample numbers with your own project's.
- Record the talk and time each slide against the notes.

## What this lab covers
Present an engagement two ways: an architecture talk for engineers and an impact demo for the client, with numbers anyone can trace.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Slides
2. Impact demo

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files
- The client meeting (claims director doubts the 14 minutes): a live meeting cannot be held for the recording

See `CHANGES.md` for what was corrected compared with the first version of these files.
