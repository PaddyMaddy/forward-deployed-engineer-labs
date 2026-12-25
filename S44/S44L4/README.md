# A Catalog Assistant with Evals and SSO for Back-Office Users: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match FastAPI or .NET, Entra ID as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Add AI to a modernized app the enterprise way: real sign-in with roles, numbers from the database, drafts a person approves, and evals that catch made-up claims.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project at the start of this lecture (= final of the previous lecture). Work in this folder. |
| `final/` | The project at the end of this lecture, with its tests |
| `COMMANDS.md` | Every command shown in the video, in order |
| `model-answer/` | One way to solve the task at the end of the video |

## Prerequisites
- The lecture "Deploying to Azure, Mapping to AWS, and the Database Cutover"
- Identity, SSO

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Optional: a Microsoft Entra ID tenant to register the API and its app roles.

## Steps (same order as the video)
1. Read auth.py and writer.py.
2. Run try_sso and read each status code.
3. Run the evals.
4. Add a risky word to a draft and run the evals again.
5. Run `pytest -q`.

## Expected output
```
no token        401  sign in required
reader asks     200  Classic white mug (PaddyMaddy Home): 9.50, 120 in stock
reader drafts   403  app role Catalog.Editor required
editor drafts   200  Oak desk lamp from Nordic Craft (sample). Desk lamp with an oak base and a fabric shade, E27. A good choice in our lamp range at 59.00.
wrong audience  401  invalid token: Audience doesn't match
expired token   401  invalid token: Signature has expired

15/15 passed
```

## Troubleshooting
- 401 Audience doesn't match with a real token -> Request the token for api://eshop-catalog-assistant/.default, not for Microsoft Graph
- roles claim missing -> Assign the user or group to an app role in Enterprise applications

## Try it yourself
- Replace draft() with a real model in your tenant and keep the evals.
- Add a 'Catalog.Editor can save' endpoint that writes an audit record.

## What this lab covers
Add AI to a modernized app the enterprise way: real sign-in with roles, numbers from the database, drafts a person approves, and evals that catch made-up claims.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Run the API
3. Sign-in rules and evals
4. Real tenant (optional)
5. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
