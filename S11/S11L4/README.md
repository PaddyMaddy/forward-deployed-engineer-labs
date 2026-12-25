# Next.js Components, Routing, Forms, Tables and API Calls: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Build a real Next.js front end for an internal API: pages that render on the server, a detail route, filters in the URL, a validated form, and every state a user can hit (loading, empty, error, not found).

## What's inside
| Folder / file | What it is |
|---|---|
| `backend/` | FastAPI tickets API with sample data and tests |
| `web/app/` | Pages, layouts, the Server Action and the error / not-found states |
| `web/components/` | Table, badge and filters |
| `web/lib/api.ts` | All calls to the backend, server-side only |
| `web/package.json etc.` | Next.js 16, React 19, Tailwind CSS 4, Zod 4, TypeScript 7 |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "TypeScript Essentials and a Responsive Page" (TypeScript), "A Typed, Packaged Python Project with uv, mypy and Logging" (FastAPI)
- Node.js LTS and Python 3.13

## Setup
1. Install Node.js LTS and Python 3.13.
2. Backend: `cd backend`, create a venv, `uv pip install -r requirements.txt`, go back up one folder.
3. Front end: `cd web`, `cp .env.example .env.local`, `npm install`.

## Steps (same order as the video)
1. Start the backend and open /docs.
2. Start the front end (`npm run dev`) and open the home page.
3. Open Tickets; search and filter; open a ticket; try an unknown number.
4. Submit the New ticket form with bad values, then good values.
5. Stop the backend and reload the list.
6. Run `npm run build`.

## Expected output
```
Home: Open 5 | Critical 2 | Unassigned 3
/tickets: 6 tickets
/tickets?q=vpn: INC0010002
/tickets?priority=1: INC0010004, INC0010006
/tickets/INC9999999: Not found (HTTP 404)
Form errors: At least 5 characters | Enter a valid email
Created: /tickets/INC0010107 Printer offline on floor 3 (list: 7 tickets)
Backend down: Could not load tickets | Try again

$ npm run build
Compiled successfully
Running TypeScript ... Finished TypeScript
Route (app)
  /                  dynamic
  /tickets           dynamic
  /tickets/[number]  dynamic
  /tickets/new       static
```

## Troubleshooting
- TypeError: fetch failed / ECONNREFUSED in the terminal -> Start the backend first, and check API_BASE_URL in web/.env.local
- 'params' should be awaited / Property 'number' does not exist on type 'Promise' -> Next.js 15+ passes params and searchParams as Promises: `const { number } = await params`
- Unknown ticket page returns HTTP 200 -> A loading.tsx above the route streams the page before notFound() runs; keep the loading state inside a Suspense boundary of the list instead (as here)
- Every border is black -> Tailwind CSS 4 borders default to currentColor; keep the @layer base rule in globals.css or use border-slate-200
- Error: Cannot import "server-only" from a Client Component -> lib/api.ts is server-only on purpose; call it from server components or Server Actions

## Try it yourself
- Add a PATCH form on the detail page to assign the ticket (another Server Action).
- Add pagination to the table with ?page= in the URL.
- Show a toast after creating a ticket using a cookie set in the action.

## What this lab covers
Build a real Next.js front end for an internal API: pages that render on the server, a detail route, filters in the URL, a validated form, and every state a user can hit (loading, empty, error, not found).

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Backend (terminal 1)
2. Front end (terminal 2)
3. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
