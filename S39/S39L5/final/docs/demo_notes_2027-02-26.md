# Demo to CMH, Fri Feb 26, 2027 (sample session, sample attendees)

Shown: 200 masked past claims processed in CMH test; route split 31% straight-through, 57% review, 12% deficiency (sample
figures from the test run); a watch-list hospital claim (c09) going to review with reason watchlist_hospital; the kill switch.

| Feedback | From | Decision |
|---|---|---|
| Straight-through is lower than the PoC (31% vs 58%) | Alex Rivera (sample) | Expected on day one: BR-12 is strict and the extractor in test is the fallback until the model endpoint contract clause is active; track in UAT |
| Watch-list reason should be hidden from reviewers outside compliance | Drew Simmons (sample) | Accepted: show "compliance check" to reviewers (CP-36) |
| Queue needs the claim age in hours | Chris Walker (sample) | Accepted (CP-37) |
