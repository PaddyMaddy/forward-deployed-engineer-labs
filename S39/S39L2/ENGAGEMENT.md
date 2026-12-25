# The sample engagement: ClaimPilot for Cascade Mutual Health (sample)

All people, companies, systems and numbers here are **sample data** made for this course.

## The client
**Cascade Mutual Health (sample)** ("CMH"), a mid-size US health insurer (commercial employer plans and Medicare
Advantage plans), head office Denver, CO. Most provider claims arrive electronically (EDI 837), but about
**18,000 paper and PDF claims a month** (UB-04 and CMS-1500 forms with itemized bills) still arrive by fax-to-email
and through the mailroom, and are keyed by hand.

## The engagement
PaddyMaddy's forward deployed team builds **ClaimPilot**: AI-assisted intake of paper and PDF claims (read the
documents, extract the fields, check them, register the claim in the legacy claims system, and send only the doubtful
ones to a person).

| PaddyMaddy | Role |
|---|---|
| Paddy (lead-engineer@example.com) | Lead forward deployed engineer: architecture, build, evals |
| Maddy (engagement-lead@example.com) | Engagement lead: discovery, scoping, documents, delivery |
| Lena (sample), Marcus (sample) | FDE and QA engineer on the PaddyMaddy team |

| CMH person (sample) | Role | Interest |
|---|---|---|
| Jordan Lee (sample) | Chief Operating Officer, executive sponsor | Cost per claim, turnaround, no regulatory surprises |
| Alex Rivera (sample) | Head of Claims Operations, process owner | Turnaround, quality, the team's workload |
| Chris Walker (sample) | Intake Team Lead | Daily volumes, rework, staff morale |
| Dana Kim (sample) | Claims Intake Specialist (shadowed) | Less typing, fewer re-checks |
| Dr. Robin Hart (sample) | Director of Claims Adjudication | Clean data arriving at adjudication |
| Casey Nguyen (sample) | Head of IT Applications, owns CoreClaims | Stability of CoreClaims, change windows |
| Riley Bennett (sample) | Enterprise Architect | Standards, integration patterns, reuse |
| Sam Carter (sample) | CISO | Security, access, audit, vendor risk |
| Jamie Foster (sample) | HIPAA Privacy Officer | Minimum necessary use of PHI, business associate agreements, retention |
| Avery Collins (sample) | Finance Controller | Business case, budget, ROI |

## Systems (sample)
| System | What it is | How ClaimPilot talks to it |
|---|---|---|
| Claims mailbox `claims@cascade-mutual.example.com` | Microsoft 365 shared mailbox fed by the fax-to-email gateway | Microsoft Graph API (application permission limited to this mailbox) |
| Mailroom scans | Paper claims scanned to PDF in the Denver mailroom | Upload folder |
| CoreClaims | Legacy claims system on IBM i, green-screen (5250) for users | `ClaimRegistration` SOAP service on CMH's integration layer |
| PolicyAdmin | Enrollment and eligibility system (members, plans, coverage dates) | REST, read-only: `GET /policies/{policyNo}` |
| ServiceNow | IT service management | Table API: incidents for integration failures |
| Microsoft Entra ID | Identity | OIDC sign-in for reviewers, OAuth 2.0 client credentials for services |

## Baseline (measured in discovery week, Dec 8-9, 2026, sample)
| Measure | Value |
|---|---|
| Paper and PDF claims per month | 18,000 (21 working days) |
| Intake specialists | 40 |
| Average intake handling time | 14.0 minutes per claim (time-and-motion sample, 120 claims) |
| Claims with at least one critical keying error | 6.5% (QA sample, 400 claims) |
| Rework time per errored claim | 25 minutes |
| Claims incomplete at first submission | 22% |
| Intake turnaround (receipt to registered) | median 2.6, p90 5.0 business days |
| Fully loaded cost of an intake specialist | $64,800 a year, 1,800 productive hours = $36.00 an hour |

## Targets (agreed at the scoping workshop, Dec 15, 2026)
- Straight-through (no human touch at intake) for **60%** of claims; average intake effort **4.0 min** per claim.
- Critical-field accuracy **at least 98%** after review; keying error rate **at most 1.5%**.
- Intake turnaround p90 **at most 1 business day**.

## Rules that apply (sample engagement)
HIPAA Privacy and Security Rules: claim documents are protected health information (PHI); CMH is the covered entity,
PaddyMaddy and any model provider are business associates (business associate agreements, BAAs). CMH policy (sample):
PHI is stored and processed only in US cloud regions.

## Timeline
| When | What |
|---|---|
| Dec 7-11, 2026 | Discovery week on site (interviews, shadowing, time-and-motion) |
| Dec 15, 2026 | Scoping workshop; RAID log opened |
| Dec 18, 2026 | Business case v1.0; GenAI architecture review |
| Dec 23, 2026 | Statement of work signed (PoC + pilot) |
| Jan 8, 2027 | BRD v1.0 approved; TDD and AI specification v1.0 on Jan 15 |
| Jan 11 - Feb 19, 2027 | Sprints 1-3 (two weeks each) |
| Feb 22-26, 2027 | On-site deployment sprint (thin slice into the CMH test environment) |
| Mar 1-12, 2027 | UAT (cycle 1: Mar 1-5, cycle 2: Mar 8-12) |
| Mar 16-17, 2027 | Incident drill; go / no-go |
| Mar 22, 2027 | Pilot go-live (Denver and Austin intake teams: 16 specialists, 40% of volume) |
| Mar 22 - Apr 16, 2027 | Hypercare |
| Mar 22 - May 16, 2027 | KPI tracking (8 weeks) |
| May 20, 2027 | Executive close-out demo; scale-out decision |
