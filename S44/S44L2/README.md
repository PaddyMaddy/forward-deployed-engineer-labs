# Fixing Build, Tests and CVEs, Then Containers and a CI/CD Pipeline: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match eShopModernizing, Visual Studio/VS Code, GitHub Copilot modernization; Docker, GitHub Actions, Azure App Service/AKS as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Take an AI-upgraded app to production quality: fix what the agent left, remove vulnerable packages with a gate that keeps them out, and ship it as a container through CI.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project at the start of this lecture (= final of the previous lecture). Work in this folder. |
| `final/` | The project at the end of this lecture, with its tests |
| `COMMANDS.md` | Every command shown in the video, in order |
| `model-answer/` | One way to solve the task at the end of the video |

## Prerequisites
- The lecture "Assessing eShop and Upgrading with GitHub Copilot Modernization"
- CI/CD and containers

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. For the C# part: install the .NET 11 SDK and run `dotnet build eShop.Catalog.slnx` and `dotnet test eShop.Catalog.slnx` (Windows, macOS or Linux).
5. Optional: Docker Desktop for the container steps.

## Steps (same order as the video)
1. Build the starter and read the error.
2. Fix PicController and run the tests.
3. Run the vulnerability gate on the before and after reports.
4. Remove the vulnerable packages.
5. Build and run the container.
6. Read ci.yml.
7. Run `pytest -q`.

## Expected output
```
HIGH     Newtonsoft.Json 12.0.1 (direct, eShop.Catalog.Web.csproj, net11.0) https://github.com/advisories/GHSA-5crp-9r3c-p9vr
MODERATE log4net 2.0.10 (direct, eShop.Catalog.Web.csproj, net11.0) https://github.com/advisories/GHSA-4f7c-pmjv-c25w
2 vulnerable package(s); gate (fail on high or worse): FAILED

0 vulnerable package(s); gate (fail on high or worse): PASSED
```

## Troubleshooting
- The container starts but /healthz is Unhealthy -> The database is not reachable: set ConnectionStrings__CatalogDb
- azure/login fails in CI -> Add a federated credential for the repository and branch to the Entra app registration

## Try it yourself
- Add `--include-transitive` findings to a weekly scheduled workflow.
- Switch the runtime image to a chiseled (distroless) variant and compare the size.

## What this lab covers
Take an AI-upgraded app to production quality: fix what the agent left, remove vulnerable packages with a gate that keeps them out, and ship it as a container through CI.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up (Python tools and tests)
2. Build and test (.NET 11 SDK)
3. Vulnerability gate
4. Container
5. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
