# Business Requirements Document: Claims Modernization (PaddyMaddy Auto)

| Item | Value |
|---|---|
| Client | PaddyMaddy (personal auto insurance line; sample engagement) |
| Sponsor | Head of Claims |
| Version | 1.0 (signed off) |
| Owner | Paddy (forward deployed engineer) with Maddy (claims operations lead) |

## 1. Background and problem
Auto claims arrive by email, call center and independent agents. Staff re-type claim forms, photos and call notes into the legacy
claims system (CLM-1998). First notification of loss (FNOL) takes 2-3 days, simple claims wait 11 days on average, and
customers call the contact center about 40,000 times a month only to ask "what is the status of my claim?".

## 2. Goals and success measures
| ID | Goal | Measure (baseline -> target, 6 months after go-live) |
|---|---|---|
| G1 | Faster FNOL | FNOL registration time 2.5 days -> under 1 hour |
| G2 | Fewer status calls | status calls per month 40,000 -> 20,000 |
| G3 | Fast-track simple claims | share settled within 3 days 8% -> 35% |
| G4 | No loss of control | leakage and fraud referrals at least as good as today |

## 3. Scope
In: auto FNOL intake (claim form, photos, voice notes), claim-status self-service, policy-coverage check, fast-track
settlement up to $5,000, fraud referral, integrations with CLM-1998, SAP (payments), ServiceNow (fraud review queue).
Out: health and property lines, reserving, reinsurance, replacement of CLM-1998 in this phase.

## 4. Business requirements
| ID | Requirement | Priority |
|---|---|---|
| BR-01 | A customer or agent can submit an auto claim with documents, photos and a voice note in one place | Must |
| BR-02 | The system extracts claim details and checks them against the policy, citing the policy clause | Must |
| BR-03 | Simple claims under $5,000 with no red flags are proposed for fast-track settlement | Must |
| BR-04 | Every AI decision can be reviewed and overridden by an adjuster, with the reason recorded | Must |
| BR-05 | Customers and staff see the claim status from one service, whichever system holds the claim | Must |
| BR-06 | Suspected fraud creates a review task for the special investigations unit | Must |
| BR-07 | Approved payments are posted to SAP without re-typing | Should |
| BR-08 | Each business unit (tenant) sees only its own claims; roles limit what staff can do | Must |
| BR-09 | Personal data stays in US-region infrastructure and is masked in logs and traces (GLBA, state insurance data security laws) | Must |

## 5. Stakeholders
Head of Claims (sponsor), claims operations, adjusters, special investigations unit (SIU), finance (payments),
IT (CLM-1998 team, integration team, security), data protection officer, customers.

## 6. Assumptions, constraints, risks
- CLM-1998 cannot be changed except for a read-only status interface (constraint).
- Photos are taken on customers' phones; quality varies (risk: low extraction confidence -> human review).
- Regulatory: the state insurance regulator's claims handling rules, GLBA and the state insurance data security laws apply.

## 7. Sign-off
| Name | Role | Date |
|---|---|---|
| Head of Claims (sample) | Sponsor | 2026-11-12 |
| Maddy | Claims operations lead | 2026-11-12 |
