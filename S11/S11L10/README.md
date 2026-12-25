# An AI Assistant Web App Connected to a Backend API: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Put a whole assistant product together: a web app users like, a backend that owns the data, and tools the operations team can run, all tested.

## What's inside
| Folder / file | What it is |
|---|---|
| `BRIEF.md` | What to build and how it is judged (start here) |
| `backend/` | One FastAPI app: tickets + streaming chat |
| `web/` | Next.js assistant and ticket list |
| `ops_tools/` | Gradio console and Streamlit dashboard on the same API |
| `requirements.txt` | Python packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Next.js Components, Routing, Forms, Tables and API Calls", "A Streaming Chat UI with Citations and Source Links" and "Quick Operator Tools with Gradio and Streamlit" (this lab joins them)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Web app: `cd web`, `cp .env.example .env.local`, `npm install`.

## Steps (same order as the video)
1. Read BRIEF.md.
2. Start the backend and run its tests.
3. Start the web app; ask a KB question and an off-topic question; raise the ticket.
4. Check /tickets and the client bundles.
5. Start the console; suggest and assign INC0010006.
6. Start the dashboard.
7. Run all tests and `npm run build`.

## Expected output
```
Chat: 'Password reset links expire after 15 minutes ... [1]'  source [1] Reset your password KB0010003
Escalation: Ticket INC0010107 raised. The service desk will reply.
/tickets: 7 tickets | INC0010107 | Assistant could not answer: What is the cafeteria menu today? | P4 Low | Inquiry | new | Unassigned
Console: Suggested queue Hardware, priority P3 (60%). matched Hardware keywords: scanner | INC0010006 assigned to Paddy
Dashboard: Open tickets 6 | Raised by the assistant 1 | Unassigned 3
pytest -q backend: 2 passed | pytest -q ops_tools: 3 passed
```

## Troubleshooting
- The chat answers but 'Raise a ticket' fails -> The Server Action calls the backend from the Next.js server: check API_BASE_URL in web/.env.local
- ops_tools tests fail with 'address already in use' -> Port 9353 is taken; stop the other process or change PORT in test_ops_tools.py
- The dashboard says the backend is not reachable -> Start the backend first and set API_BASE_URL in the same terminal

## Try it yourself
- Let the assistant fill the ticket's queue with classify() before creating it.
- Protect the web app with the sign-in from the lecture "Authentication and Session Handling in Next.js".
- Containerize the three parts with Docker Compose (see the lecture "Volumes, Networks, Registries and Docker Compose").

## What this lab covers
Put a whole assistant product together: a web app users like, a backend that owns the data, and tools the operations team can run, all tested.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Python setup
2. Terminal 1: backend
3. Terminal 2: web app
4. Terminal 3: operator console
5. Terminal 4: dashboard
6. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
