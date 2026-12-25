# Opportunity canvas: prior authorization intake (Cascade Mutual Health, sample)

## Problem statement
Expedited prior authorization decisions take a median of 38 hours (p90 65.9) against CMH's 24-hour target, and 3.0%
(9 of 300) pass the 72-hour limit for its Medicare Advantage plans; only 12.0% of expedited requests are
decided within 24 hours. Coordinators spend 11.0 minutes of touch time per request, 35% of requests wait for a request
for information, and PA-list checks are done from memory against a 2025 printed list. The intake effort costs $47,667
a month; the real cost is the regulatory risk and the providers' chaser calls.

## The request vs the need
Requested: a provider upload portal (O7). Need: complete, checked requests in front of a nurse within minutes.
Providers already use fax and two portals; another channel scores low (O7: 2.45, "later").

## Recommended first step (O2 scores 4.80, O1 4.40, O3 4.00)
**O2 automatic eligibility, PA-list and gold-card checks** with **O1 AI extraction** of the request into the UM module,
both on the ClaimPilot platform (same extraction service, rules engine, review pattern and SOAP route), with **O3**
requests for information at arrival as a quick win. O4 (clinical summaries) next, after nurses review 50 sample
summaries. O5 (automatic determinations) not now.

## Metrics it moves
| Metric | Baseline | Target |
|---|---|---|
| Expedited decisions within 24 hours | 12.0% | at least 80% |
| Expedited decisions past 72 hours | 3.0% (9 of 300) | 0 |
| Coordinator touch time | 11.0 min | at most 4 min |
| Requests waiting for information | 35% | at most 20% (asked on arrival) |
| Requests that did not need PA reaching nurses | not measured | measure from week 1, then halve |

## Assumptions and risks
- The UM module accepts the same SOAP pattern as claims registration (confirm with Casey Nguyen, sample).
- The PA-required list can be exported as data per plan (confirm with Utilization Management).
- Clinicians keep every determination (agreed with Dr. Morgan Hayes, sample).

## Next
Scoping workshop with Taylor Brooks and Dr. Morgan Hayes (sample); measure reviewer-side wait time; cost model.
