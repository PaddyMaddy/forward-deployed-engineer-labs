# Upgrade plan with GitHub Copilot (upgrade agent)

Current product (checked 2026-11-30): GitHub Copilot upgrade (the GitHub Copilot app modernization experience for .NET):
"Modernize" on the project or solution in Visual Studio, the Upgrade agent in VS Code and the GitHub Copilot app, or the
upgrade plugin for GitHub Copilot CLI. It assesses, writes an upgrade plan, then executes the plan task by task, fixing
build errors as it goes; you review every change.

| Step | What we do | Who checks |
|---|---|---|
| 1 Assess | Run tools/assess_eshop.py (our view) and the agent's assessment; compare | FDE |
| 2 Plan | Agent plan: SDK-style project, target net11.0, ASP.NET Core MVC, EF6 to EF Core, DI, config to appsettings.json | FDE + client tech lead |
| 3 Execute | Agent runs the tasks on a branch (one commit per task) | Agent |
| 4 Review | Every diff reviewed with the checklist below; anything not understood is reverted | FDE |
| 5 Fix | Build errors, tests, advisories the agent left | FDE |

## Review checklist for agent-made changes
- [ ] Behavior kept: routes, view names, validation, paging (compare with the legacy app side by side)
- [ ] No System.Web left (search for System.Web, HttpContext.Current, Server.MapPath)
- [ ] Packages: legacy packages removed or replaced, none with known advisories
- [ ] Configuration: secrets not in appsettings.json (Key Vault / user secrets)
- [ ] Data: EF Core model maps to the existing tables (no accidental schema change)
- [ ] Tests run and pass; new tests for anything the agent rewrote by hand
