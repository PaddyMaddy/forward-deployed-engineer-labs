# A Streaming Chat UI with Citations and Source Links: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Stream an AI answer into a React UI token by token, show citations that link to their sources, and handle stop, empty and error states properly.

## What's inside
| Folder / file | What it is |
|---|---|
| `backend/` | FastAPI SSE endpoint, sample knowledge base and tests |
| `web/app/api/chat/route.ts` | Streams the backend through the Next.js server |
| `web/lib/sse.ts` | Reads Server-Sent Events from fetch() |
| `web/components/Chat.tsx` | The chat UI |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Next.js Components, Routing, Forms, Tables and API Calls"
- Retrieval basics (what a citation points to)

## Setup
1. Backend: create a venv in backend/ and install requirements.txt.
2. Front end: `cd web`, `cp .env.example .env.local`, `npm install`.

## Steps (same order as the video)
1. Start the backend and look at the raw stream with curl.
2. Read route.ts, sse.ts and Chat.tsx.
3. Start the front end and ask the VPN question.
4. Watch the EventStream in DevTools.
5. Ask an off-topic question, press Stop during an answer, and trigger the simulated error.

## Expected output
```
$ curl -N ... /api/chat
event: sources
data: [{"n": 1, "id": "KB0010001", "title": "Fix VPN drops on the PaddyMaddy client", "url": "https://paddymaddy.com/kb/vpn-drops"}, {"n": 2, "id": "KB0010005", ...}]

event: token
data: {"text": "VPN "}
...
event: done
data: {"citations": [1, 2]}

Browser: first words after ~0.2 s, full answer after ~2.5 s, ending '... avoid public Wi-Fi extenders. [2]'
[1] Fix VPN drops on the PaddyMaddy client KB0010001
[2] VPN and Wi-Fi at home: checklist KB0010005
```

## Troubleshooting
- The whole answer appears at once -> Something is buffering: keep Cache-Control no-cache / X-Accel-Buffering no, and do not await res.json() or res.text() on a stream
- Garbled characters in the middle of words -> Decode with TextDecoder({ stream: true }) as in sse.ts; a chunk can end inside a multi-byte character
- Stop does not stop the backend -> Pass req.signal to the upstream fetch in route.ts so the abort travels all the way
- Citation [3] shows as plain text -> Only markers that match a source in the sources event become links: the model cited something it was not given

## Try it yourself
- Replace generate() with a real LLM call (stream=True) and keep the same events.
- Show a source preview card when hovering a citation.
- Render Markdown in answers safely (no raw HTML).

## What this lab covers
Stream an AI answer into a React UI token by token, show citations that link to their sources, and handle stop, empty and error states properly.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Backend (terminal 1)
2. Look at the raw stream (terminal 2)
3. Front end (terminal 3)
4. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
