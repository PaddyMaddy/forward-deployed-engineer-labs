# GitHub Copilot Modernization on a .NET Framework App: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Upgraded solution (any OS with the .NET 10 SDK)

```bash
cd final
dotnet build PaddyMaddy.Invoicing.slnx
dotnet run --project src/PaddyMaddy.Invoicing
dotnet test --solution PaddyMaddy.Invoicing.slnx
```

## 2. Legacy project (Windows, Visual Studio)

```bash
msbuild starter/PaddyMaddy.Invoicing.csproj /restore
starter\bin\Debug\PaddyMaddy.Invoicing.exe
```
