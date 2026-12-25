# Fixing the build, tests and advisories; container and CI

## What the upgrade agent left (found in review)
| Problem | Fix | Proof |
|---|---|---|
| PicController still used System.Web (HttpContext.Current.Server.MapPath): build error | IWebHostEnvironment + Path.GetFileName (also closes a path-traversal hole) | PicControllerTests |
| Newtonsoft.Json 12.0.1 (GHSA-5crp-9r3c-p9vr, high) carried over | Removed: System.Text.Json is used | cve_gate: 0 findings |
| log4net 2.0.10 (GHSA-4f7c-pmjv-c25w, moderate) carried over | Removed: ILogger (Microsoft.Extensions.Logging) | cve_gate: 0 findings |
| Classic Application Insights SDK | Azure Monitor OpenTelemetry Distro, on when APPLICATIONINSIGHTS_CONNECTION_STRING is set | config |

## Container
Multi-stage Dockerfile: sdk:11.0 to build, aspnet:11.0 to run, non-root (APP_UID), port 8080, health on /healthz.

## CI (.github/workflows/ci.yml)
restore, build, test, vulnerable-package gate (fails on high or critical), then on main: OIDC login to Azure (no stored
secrets), build and push the image to Azure Container Registry tagged with the commit SHA.
