# Deploying to Azure, Mapping to AWS, and the Database Cutover: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Docker, GitHub Actions, Azure App Service/AKS as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Deploy a modernized app to Azure without passwords, know its AWS equivalent, and rehearse the database cutover until it is boring.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project at the start of this lecture (= final of the previous lecture). Work in this folder. |
| `final/` | The project at the end of this lecture, with its tests |
| `COMMANDS.md` | Every command shown in the video, in order |
| `model-answer/` | One way to solve the task at the end of the video |

## Prerequisites
- The lecture "Fixing Build, Tests and CVEs, Then Containers and a CI/CD Pipeline"
- An Azure subscription for the deployment steps (optional)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Optional: Azure CLI with Bicep and a subscription for the deployment.

## Steps (same order as the video)
1. Read main.bicep and cd.yml.
2. Deploy with the Azure CLI (optional).
3. Read the AWS mapping in docs/05.
4. Rehearse the cutover, then force a rollback.
5. Run `pytest -q`.

## Expected output
```
1. writes frozen (MAINTENANCE flag)
2. data copied
3. reconcile CatalogBrand  ... -> match
3. reconcile CatalogType   ... -> match
3. reconcile Catalog       source {'rows': 8, 'hash': 'a7e78363b8f9ac3c', 'sum_price': '263.90', 'sum_stock': 610} target {...same...} -> match
4. connection switched to the target
5. smoke test: first item 'Classic white mug' by PaddyMaddy Home
6. writes unfrozen; cutover window 0.061 s (rehearsal); CUTOVER DONE
```

## Troubleshooting
- The web app cannot pull the image -> The AcrPull role assignment takes a few minutes; restart the app
- Login failed for <token-identified principal> -> Create a database user for the web app's identity: CREATE USER [app-name] FROM EXTERNAL PROVIDER

## Try it yourself
- Add a staging deployment slot and swap after the smoke test.
- Write the Terraform or CDK version of the AWS column.

## What this lab covers
Deploy a modernized app to Azure without passwords, know its AWS equivalent, and rehearse the database cutover until it is boring.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up (Python tools and tests)
2. Deploy (needs Azure)
3. Cutover rehearsal
4. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files
- Needs a hosted GitHub repository with a protected 'production' environment and required reviewers

See `CHANGES.md` for what was corrected compared with the first version of these files.
