# Streaming Answers and Handoff to Human Agents: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Next.js, FastAPI, PostgreSQL, Redis as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Stream LLM answers to a browser with Server-Sent Events and design a clean bot-to-human hand-off.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project from the lecture "The Platform Stack and RAG over Docs with Workflow Triggers". Work here. |
| `final/backend/app/streaming.py` | SSE helpers |
| `final/backend/app/handoff.py` | Hand-off rules and queue |
| `final/web/app/agent/page.tsx` | Agent console |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "The Platform Stack and RAG over Docs with Workflow Triggers" (starts from its final/)

## Setup
1. As in the lecture "The Platform Stack and RAG over Docs with Workflow Triggers"; for the web app Node.js 22 LTS and `npm install` in `web/`.

## Steps (same order as the video)
1. Add streaming and try it with curl -N.
2. Add the hand-off rules and agent endpoints.
3. Use the widget and the agent console side by side.
4. Run the tests.

## Expected output
```
event: token
data: "Refunds "

event: token
data: "go "
...
$ pytest -q
9 passed
```

## Troubleshooting
- The whole answer arrives at once -> A proxy is buffering: send X-Accel-Buffering: no and Cache-Control: no-cache (the API does), and use curl -N
- 409 'claim the conversation first' -> An agent must claim a chat before replying, so two agents never answer the same customer

## Try it yourself
- Push agent replies to the widget with a second SSE stream instead of polling.
- Add a 'back to bot' button for the agent.

## What this lab covers
Stream LLM answers to a browser with Server-Sent Events and design a clean bot-to-human hand-off.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Backend
2. Web
3. The hand-off with curl
4. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Customer widget in a browser (first question, a miss): needs the API, the worker and the web app together
- Widget, second miss and the hand-off message
- Widget header pill with our team, assistant silent
- Agent console at /agent in a second browser session beside the widget
- Maddy joins and replies, the reply appears in the widget

See `CHANGES.md` for what was corrected compared with the first version of these files.
