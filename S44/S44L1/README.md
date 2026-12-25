# Assessing eShop and Upgrading with GitHub Copilot Modernization: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match eShopModernizing, Visual Studio/VS Code, GitHub Copilot modernization as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Assess a legacy .NET Framework app with evidence, then use an AI upgrade agent and review its work like a senior engineer.

## What's inside
| Folder / file | What it is |
|---|---|
| `final/` | The project at the end of this lecture, with its tests |
| `COMMANDS.md` | Every command shown in the video, in order |
| `model-answer/` | One way to solve the task at the end of the video |

## Prerequisites
- Discovery
- A GitHub Copilot plan for the agent steps (optional)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. For the C# part: install the .NET 11 SDK and run `dotnet build eShop.Catalog.slnx` and `dotnet test eShop.Catalog.slnx` (Windows, macOS or Linux).

## Steps (same order as the video)
1. Read the brief.
2. Download the legacy files and run the assessment.
3. Run the Copilot upgrade agent on your own copy of eShopModernizing (optional).
4. Review src/ with the checklist in docs/03.
5. Run `pytest -q`.

## Expected output
```
- Target framework today: .NET Framework 4.7.2 (old-style project), 20 C# files
- Proposed target: net11.0 (ASP.NET Core MVC on Linux containers)
- NuGet packages: 42 (7 are client-side libraries to move to libman or npm)
- Known advisories (GitHub Advisory Database, withdrawn ones skipped): 2
- Code that needs rework: System.Web x22, HttpContext.Current x4, ConfigurationManager x3, EF6 (System.Data.Entity) x5, Global.asax / Application_Start x1
  ADVISORY log4net@2.0.10: GHSA-4f7c-pmjv-c25w CVE-2026-40021 medium - Apache Log4net: Silent log event loss ... (fixed in 3.3.0)
  ADVISORY Newtonsoft.Json@12.0.1: GHSA-5crp-9r3c-p9vr CVE-2024-21907 high - Improper Handling of Exceptional Conditions in Newtonsoft.Json (fixed in 13.0.1)
```

## Troubleshooting
- HTTP 403 from api.github.com -> Unauthenticated GitHub API calls are rate limited: wait, or use --offline data/advisories-2026-11-30.json
- Your advisory list is longer -> New advisories are published all the time: that is why the check runs live

## Try it yourself
- Add the transitive packages to the advisory check.
- Run the upgrade agent on the WebForms project of eShopModernizing and compare its plan.

## What this lab covers
Assess a legacy .NET Framework app with evidence, then use an AI upgrade agent and review its work like a senior engineer.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Assess
3. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
