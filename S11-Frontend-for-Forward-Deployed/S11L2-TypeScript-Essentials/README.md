# TypeScript Essentials and a Responsive Page: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Write type-safe TypeScript for real data and build a page that works on a phone and a wide screen, with no framework.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The page at the start of the demo. Work in this folder. |
| `src/` | Finished TypeScript: types, helpers, the page script, tests |
| `public/` | index.html, styles.css, sample data; `npx tsc` writes the JavaScript into public/js/ |
| `package.json, tsconfig.json` | TypeScript 7 setup |
| `test_page.py` | Optional pytest check of the same tests and the page basics |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Web Foundations for Python Engineers: HTML, CSS, JS and TypeScript" (web foundations)
- Node.js LTS installed
- Python 3 (only to serve the folder)

## Setup
1. Install Node.js LTS (24 or 26; 22 works until April 2027).
2. Open a terminal in this folder (or in starter/) and run `npm install`.

## Steps (same order as the video)
1. Write src/types.ts.
2. Write src/tickets.ts and watch the never check catch a missing case.
3. Write src/main.ts.
4. Compile with `npx tsc`.
5. Run `node --test src/tickets.test.ts`.
6. Write the responsive CSS.
7. Serve `public/` and test at 390 px and 1280 px in DevTools.

## Expected output
```
$ node --test src/tickets.test.ts
# tests 3
# pass 3
# fail 0

In the browser (http://localhost:8080):
7 open | 2 critical | 5 unassigned
BAD-1: number must start with INC
first card: INC0010004 Laptop battery swelling
390 px: 1 column | 1280 px: sidebar 224px + 3 columns
Priority = Critical: INC0010004, INC0010006
```

## Troubleshooting
- The page stays on 'Loading...' and the console shows a CORS or file:// error -> Open it through the web server (`python -m http.server`), not by double-clicking index.html
- Failed to load module script ... tickets.ts -> Run `npx tsc` first: the browser loads public/js/*.js, which tsc writes with .js imports
- error TS5102: Option 'baseUrl' has been removed -> TypeScript 7 removed baseUrl, moduleResolution node10 and target es5; use the tsconfig in this folder
- node --test: SyntaxError on an enum -> Node strips only erasable types; use union types instead of enum (erasableSyntaxOnly catches this in tsc)
- What do the tsconfig options do? (the file has no comments so any JSON tool can read it) -> erasableSyntaxOnly: only types Node can strip (no enum, no namespace); rewriteRelativeImportExtensions: ./tickets.ts becomes ./tickets.js in the output; TypeScript 7 already defaults to strict and module esnext

## Try it yourself
- Add a search box that filters by title, typed as a pure function with a test.
- Show a 'Resolved' toggle and keep the stats correct.
- Add `"strictBuiltinIteratorReturn": true` and see what changes.

## What this lab covers
Write type-safe TypeScript for real data and build a page that works on a phone and a wide screen, with no framework.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Install and build
2. Test
3. Serve

See `CHANGES.md` for what was corrected compared with the first version of these files.
