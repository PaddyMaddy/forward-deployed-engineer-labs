# AI Claims Intake: Documents, Images, Voice Notes and Policy RAG: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Python/Java, LangGraph, MCP, pgvector, Next.js as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Combine documents, images, audio and policy RAG into one explainable intake decision with LangGraph.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project from the lecture "Strangling the Legacy Claims-Status Capability". Work here. |
| `final/intake/` | Extraction, perception, policy RAG, graph, CLI |
| `final/data/claims/` | Three claim packs (sample) |
| `final/data/policies/` | Policy wording and records (sample) |

## Prerequisites
- The lecture "Strangling the Legacy Claims-Status Capability" (starts from its final/)

## Setup
1. Open a terminal in `final/` (or `starter/` to build it yourself).
2. `uv venv`, activate it, then `uv pip install -r requirements.txt`.

## Steps (same order as the video)
1. Read the claim packs.
2. Build extraction and perception.
3. Build the policy RAG.
4. Build the graph and run the three packs.
5. Run the tests.

## Expected output
```
ROUTE: FAST_TRACK  payable estimate $1,550
ROUTE: ADJUSTER  payable estimate $13,750
ROUTE: SIU  payable estimate $0
$ pytest -q
12 passed
```

## Troubleshooting
- pydantic ValidationError for loss_date -> The form must use YYYY-MM-DD; production extraction asks the model for that format

## Try it yourself
- Add the late-notification check (AUTO-5.1) as a red flag.
- Plug in WhisperSpeech with a real audio file.

## What this lab covers
Combine documents, images, audio and policy RAG into one explainable intake decision with LangGraph.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order.

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
