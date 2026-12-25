# CR-004: claims from watch-list hospitals must never go straight through (raised Wed Feb 24, 2027, mid-sprint)

| | |
|---|---|
| Raised by | Drew Simmons (sample), Chief Compliance Officer, CMH |
| Request | Claims from hospitals on compliance's watch list (weekly CSV) must go to review with the reason "watchlist_hospital" |
| Why now | Compliance letter of Feb 23 (sample); must be in place before UAT (Mar 1) |

## Impact analysis (Wed Feb 24, 14:00)
| Area | Impact |
|---|---|
| Rules | New BR-16 (fail -> review, reason watchlist_hospital); rules version 1.0.0 -> 1.1.0 |
| Data | `data/hospital_watchlist.csv` from compliance, refreshed weekly (owner: Drew Simmons, sample) |
| Effort | 1 day (rule 2 h, data load 1 h, tests and evals 3 h, docs 1 h) |
| Sprint scope | Swap: "review queue shows reason in words" (CP-35, 2 points) moves to sprint 4 |
| Risk | Watch list keyed by NPI: a hospital with a wrong NPI on the bill slips through -> also match the hospital name |
| Evals | Golden inbox gets c09 (watch-list hospital); all other routes must stay the same (no regression) |

## Decision
Approved by Alex Rivera (sample) at 16:30 on Feb 24 with the swap above. Implemented Thursday, demonstrated Friday Feb 26.
