# Enterprise constraints met by the slice (deployment notes, Feb 22-26, 2027)

## Credentials
- No secret in code, config files or this repository. `.env.example` shows names only.
- In CMH's tenant: managed identity for Blob, Service Bus, Key Vault and PostgreSQL; client credentials for PolicyAdmin
  (certificate in Key Vault); WS-Security credentials for CoreClaims in Key Vault, rotated by CMH IT every 90 days.
- PaddyMaddy engineers use named CMH accounts with just-in-time elevation (Entra Privileged Identity Management, approved per day).

## Network
- The slice runs in the test subscription, East US; outbound only through CMH's egress proxy to an allowlist:
  the model endpoint (ADR-0002), `login.microsoftonline.com`, `graph.microsoft.com`; PolicyAdmin and CoreClaims through private endpoints.
- No inbound internet: the review workbench is reached through CMH's application gateway (WAF) from the corporate network.

## Identity
- Users: Entra ID sign-in, app roles reviewer, team_lead, ops_viewer, admin. Services: app roles claims.submit, claims.register.
- The API checks signature (tenant JWKS), issuer, audience (`api://claimpilot` in the lab, the API's client ID in the CMH tenant), expiry and roles on every call (tests in `tests/test_auth.py`).
  In the lab the same code checks tokens from `lab/mock_idp.py`.

## Customer data in the slice
- Test environment: masked copies of 1,000 past claims approved by the HIPAA Privacy Officer (RAID A-03); never on laptops.
- This exercise folder contains sample data only.

## Security review checkpoint (before UAT entry)
| Item | Evidence | Status (sample) |
|---|---|---|
| Threat model incl. prompt injection | Review record F-01, tests | Done Feb 24 |
| Secrets scan of the repository | CI job `secrets-scan` | Done, 0 findings |
| Dependency vulnerabilities | `pip-audit` in CI | Done, 0 high |
| Access review of app roles | Entra ID export | Done Feb 25 |
| Logs without personal data | `tests/test_telemetry.py` + log sample | Done |
| Pen test of the workbench | External tester, Mar 8 (D-04) | Planned |
