# GitHub Copilot Modernization on a .NET Framework App: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match GitHub Copilot modernization in Visual Studio / VS Code as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Run an AI-assisted .NET upgrade the controlled way: assessment, plan, small reviewed commits, and tests that prove the numbers did not change.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The .NET Framework 4.8 app as found |
| `final/` | The upgraded .NET 10 solution with tests |
| `upgrades/` | Example assessment, plan and tasks in the agent's structure |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "AI-Assisted Modernization Tools: What They Do and Where They Fail"
- Windows with Visual Studio for the agent part; any OS with the .NET 10 SDK for the result

## Setup
1. Install the .NET 10 SDK.
2. For the agent: Visual Studio 2026 (or 2022 17.14.17+) with GitHub Copilot, or VS Code with GitHub Copilot Chat.

## Steps (same order as the video)
1. Read the starter and list what blocks .NET 10.
2. Run the agent (Modernize / @upgrade) on a copy of the starter, guided mode.
3. Compare its plan with upgrades/plan.md.
4. Build, run and test `final/`.

## Expected output
```
PM-INV-001 PaddyMaddy Retail (sample)   net  12,500.00  tax  1,031.25  gross  13,531.25
PM-INV-002 PaddyMaddy Retail (sample)   net  18,700.50  tax  1,542.79  gross  20,243.29
PM-INV-003 Acme Retail (sample)         net  22,000.00  tax      0.00  gross  22,000.00
PM-INV-004 Nordic Parts (sample)        net  15,000.00  tax    975.00  gross  15,975.00
PM-INV-005 Nordic Parts (sample)        net       0.10  tax      0.01  gross       0.11
TOTAL gross 71,749.65 (5 invoices); exchange rates offline (expected in the lab)
{"Number":"PM-INV-001","Customer":"PaddyMaddy Retail (sample)","Net":12500.00,"Tax":1031.25,"Gross":13531.25}

dotnet test: Test run summary: Passed!  total: 6  failed: 0  succeeded: 6  skipped: 0
```

## Troubleshooting
- dotnet test: 'Testing with VSTest target is no longer supported' -> xUnit v3 runs on Microsoft.Testing.Platform: keep the "test" runner setting in global.json
- BinaryFormatter throws PlatformNotSupportedException -> It is removed from .NET 9+: switch to System.Text.Json (as the plan does)

## Try it yourself
- Your task from the video: add a sixth invoice to `invoices.csv` for Oregon (sample rate zero, net 1,234.56). Predict the tax, the gross and the new total, run the app, and add a golden-value test for the new line.
- Ask the agent to upgrade to .NET 11 and compare the plan (STS vs LTS).
- Add a test that the JSON cache round-trips.

## What this lab covers
Run an AI-assisted .NET upgrade the controlled way: assessment, plan, small reviewed commits, and tests that prove the numbers did not change.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Upgraded solution (any OS with the .NET 10 SDK)
2. Legacy project (Windows, Visual Studio)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Copilot modernization agent in Visual Studio needs Visual Studio and a paid GitHub Copilot subscription

See `CHANGES.md` for what was corrected compared with the first version of these files.
