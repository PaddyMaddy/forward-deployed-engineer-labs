# Upgrade plan (sample, structure as produced by GitHub Copilot modernization)

Target: .NET 10 (LTS). Strategy: in-place, all-at-once (one project). Git: one commit per task, branch `upgrade/net10`.

1. Add test project with golden values for InvoiceCalculator (recorded from the .NET Framework build).
2. Convert the project to SDK-style targeting net10.0; remove packages.config.
3. Replace App.config appSettings with appsettings.json + Microsoft.Extensions.Configuration.Json.
4. Replace BinaryFormatter cache with System.Text.Json.
5. Replace WebClient with HttpClient (timeout, exception filter).
6. Remove Newtonsoft.Json; build, run tests, run the app and compare its output with the old output.
