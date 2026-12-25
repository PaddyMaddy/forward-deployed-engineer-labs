# Tool-Execution Views, Approval Screens and Retry States: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Show what an AI agent is doing, step by step, and keep a person in control of anything that changes data.

## What's inside
| Folder / file | What it is |
|---|---|
| `backend/` | The run state machine with four simulated tools, and its tests |
| `web/components/` | Tool-call card, approval card and the run view |
| `web/app/` | Pages and the API proxy |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Next.js Components, Routing, Forms, Tables and API Calls" and "A Streaming Chat UI with Citations and Source Links"
- Agent basics help, but are not required

## Setup
1. Backend: create a venv in backend/ and install requirements.txt.
2. Front end: `cd web`, `cp .env.example .env.local`, `npm install`.

## Steps (same order as the video)
1. Read backend/runs.py (the states).
2. Start both parts.
3. Run with 1 failure: approve, watch the automatic retry.
4. Run with 3 failures: approve, then Retry step.
5. Run with 0 failures and reject with a reason.

## Expected output
```
Run 1 (1 failure):  lookup_incident ✓ | search_kb ✓ | approval card -> Approve | reset_vpn_profile ✓ Approved by Paddy
                    post_work_note: ServiceNow answered 503 Service Unavailable. Retrying automatically in 2s.
                    post_work_note ✓ Attempt 2 of 3 | Completed
Run 2 (3 failures): post_work_note: ServiceNow answered 503 Service Unavailable (gave up after 3 attempts) [Retry step] | Failed
                    Retry step -> Completed
Run 3 (reject):     reset_vpn_profile Rejected by Paddy: User is presenting to a customer until 3 pm | post_work_note skipped | Stopped by a reviewer
```

## Troubleshooting
- The page never leaves 'Loading run...' -> The backend is not running or API_BASE_URL is wrong; the proxy answers 500
- Durations look longer than the tool times -> The backend advances runs when the page polls (every 700 ms), so times are rounded up to the next poll
- Reject stays disabled -> Type a reason: rejections must say why (the API also refuses an empty reason with 422)

## Try it yourself
- Push updates with Server-Sent Events instead of polling (reuse lib/sse.ts from the lecture "A Streaming Chat UI with Citations and Source Links").
- Add an 'edit arguments before approving' option with a diff of what changes.
- Record every decision in an audit log table and show it on the run page.

## What this lab covers
Show what an AI agent is doing, step by step, and keep a person in control of anything that changes data.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Backend (terminal 1)
2. Front end (terminal 2)
3. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
