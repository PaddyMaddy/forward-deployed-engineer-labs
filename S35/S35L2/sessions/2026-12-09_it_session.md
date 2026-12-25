# IT session: Casey Nguyen (sample), Head of IT Applications; Riley Bennett (sample), Enterprise Architect

| | |
|---|---|
| Date, length | Dec 9, 2026, 60 min |
| PaddyMaddy | Paddy |

## Systems and interfaces
| System | Interface available today | Owner | Notes |
|---|---|---|---|
| CoreClaims (IBM i) | `ClaimRegistration` SOAP service on the integration layer (used by the mailroom data-entry app since 2019) | Casey Nguyen (sample) | Accepts an external reference; returns the existing claim number if the reference was registered before (to confirm) |
| PolicyAdmin | REST `GET /policies/{policyNo}` (read-only, OAuth client credentials) | Riley Bennett (sample) | Rate limit 20 requests/s per client |
| Claims mailbox | Exchange Online shared mailbox | CMH M365 team | Graph application access must be scoped to this one mailbox |
| Intake register | Excel on a file share | Claims operations | Not a system of record; to be retired |
| ServiceNow | Table API | IT service desk | Integration incidents go to the "Claims Applications" group |

## Constraints
- CoreClaims changes only in the quarterly release window (next: Mar 15, 2027). Using the existing SOAP service needs no CoreClaims change.
- All new services in CMH's Azure tenant, East US; private endpoints; security review before go-live.
