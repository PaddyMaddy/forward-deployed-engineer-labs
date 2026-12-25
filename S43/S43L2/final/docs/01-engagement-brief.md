# Engagement brief: card-operations modernization (Harbor Card Services, sample client)

| | |
|---|---|
| Client sponsor | Head of Card Operations (sample client) |
| Delivery lead | Paddy (PaddyMaddy FDE) · second FDE: Maddy |
| Duration | 12 weeks, discovery first (weeks 1-2) |
| System | CardDemo-based card management: CICS online screens, nightly batch (posting, interest, statements), VSAM files, some Db2 |

## Why now (the client's words, from the kickoff)
1. Mainframe running cost keeps rising; the nightly batch window is full.
2. Two of the three COBOL developers retire within 18 months; changes to interest rules take 6-8 weeks.
3. Card-operations staff answer customer questions about interest by reading screens and batch reports by hand.

## Goals and how we will measure them
| Goal | Measure | Baseline | Target (end of engagement) |
|---|---|---|---|
| Move one business capability off the mainframe, safely | Capability live on the new platform with a parallel run | 0 | Interest calculation, 0 unexplained differences over 2 cycles |
| Faster rule changes | Lead time for an interest-rule change | 6-8 weeks | under 1 week, with tests |
| Help operations staff | Time to answer "why was I charged this interest?" | about 20 minutes | under 2 minutes with the assistant |
| Leave the team able to continue | Handover accepted; client engineers run the next capability | - | Yes |

## Scope
- In: discovery and inventory of the whole application; modernizing ONE capability end to end (chosen in week 2);
  its data; routing; comparison with AWS Transform for mainframe; an assistant for card-operations staff; handover.
- Out: rewriting the online CICS screens; production cutover of more than one capability; card network and payment changes.

## Constraints
- No production data leaves the client: we work with masked extracts and the sample data in this repository.
- Mainframe changes only in the monthly change window; the legacy batch stays the system of record until sign-off.
- Every generated or AI-assisted change is reviewed and tested by a person before it is merged.

## Risks (first view)
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Undocumented business rules in COBOL | High | High | Characterization tests on real outputs before any rewrite |
| Data conversion errors (packed/zoned decimals, signs) | Medium | High | Copybook-driven conversion + reconciliation by count, sum and hash |
| Key people unavailable | Medium | Medium | Interview early; record decisions in ADRs |
