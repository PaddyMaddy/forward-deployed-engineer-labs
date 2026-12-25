# Incident drill (tabletop): "amounts shifted by a factor of 100" - Mar 16, 2027, 15:00-16:30

Participants (sample): Paddy (incident lead), Maddy (communications), Lena (fixer), Marcus (scribe), Chris Walker, Casey Nguyen, Alex Rivera.

## Scenario injected by the facilitator
After a model provider update, the extraction returns `5240000` instead of `52400.00` for some amounts (decimal point lost).

## Timeline (drill time)
| T+ | Event / decision |
|---|---|
| 0 | Facilitator: "Reviewer Dana reports a claim of $5,240,000 for a 2-day admission." |
| 3 | BR-07 should fail (claimed above bills): check shows bills are also misread, so BR-07 passes. **Gap 1 found.** |
| 6 | Incident lead declares Sev1 (wrong money possible); opens a bridge; scribe starts the timeline |
| 10 | Query: claims registered today with claimed amount above $500,000: 3 found |
| 12 | Decision: kill switch to manual (rollback step T+0); comms to team leads |
| 20 | Reconcile today's registrations; 3 claims flagged for correction in CoreClaims |
| 35 | Root cause hypothesis: model output format change; eval gate did not run because no code changed. **Gap 2 found.** |
| 50 | Fix plan: pin model version (already pinned? check: alias used in test only); add amount sanity rule; nightly eval on production samples |
| 90 | Drill closed |

## Actions (all closed before go-live, see checklist GL-11)
| # | Action | Owner | Done |
|---|---|---|---|
| 1 | New rule BR-17: amount above 20x the median for the procedure type or above $1,000,000 goes to review | Lena (sample) | Mar 17 |
| 2 | Nightly eval on 50 production claims (shadow) with alert on any amount difference | Paddy | Mar 17 |
| 3 | Confirm pinned model ids everywhere, including test configuration | Paddy | Mar 17 |
