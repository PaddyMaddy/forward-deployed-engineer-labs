# Upgrade assessment: PaddyMaddy.Invoicing (.NET Framework 4.8 -> .NET 10)

> Sample, written for this course in the structure GitHub Copilot modernization uses (`.github/upgrades/<scenarioId>/`).
> Your agent's wording will differ; check every item against the code.

| # | Finding | Where | Severity | Proposed change |
|---|---|---|---|---|
| 1 | Old-style project file with packages.config | PaddyMaddy.Invoicing.csproj, packages.config | Blocking | Convert to SDK-style, PackageReference |
| 2 | BinaryFormatter is removed in .NET 9+ (always throws) | Program.cs (cache) | Blocking | System.Text.Json |
| 3 | WebClient is obsolete (SYSLIB0014) | Program.cs (exchange rates) | Warning | HttpClient |
| 4 | ConfigurationManager / App.config appSettings | Program.cs, App.config | Warning | Microsoft.Extensions.Configuration + appsettings.json |
| 5 | Newtonsoft.Json 13.0.1 only for one call | Program.cs | Optional | System.Text.Json (one fewer dependency) |
| 6 | No tests for InvoiceCalculator | - | Risk | Add golden-value tests BEFORE changing code |
