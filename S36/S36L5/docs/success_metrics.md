# Success metrics, baselines and acceptance criteria: ClaimPilot (v1.0, Dec 16, 2026)

| # | Metric | Definition | Baseline | Pilot target | Measured by | How often | Owner |
|---|---|---|---|---|---|---|---|
| M1 | Intake effort per claim | Minutes of assistant or reviewer time per claim (system timestamps + time study) | 14.0 min | at most 5.0 min (pilot), 4.0 min (production) | Workbench timestamps; one-week time study in week 4 | Weekly | Alex Rivera (sample) |
| M2 | Straight-through rate | Share of claims registered with no human touch at intake | 0% | at least 50% (pilot), 60% (production) | ClaimPilot database | Daily | Paddy |
| M3 | Critical keying error rate | Share of claims with at least one wrong critical field, found by QA | 6.5% | at most 1.5% | CMH QA sample of 200 claims a week | Weekly | Chris Walker (sample) |
| M4 | Intake turnaround p90 | Receipt to registration, business days | 5.0 | at most 1.0 | CoreClaims + ClaimPilot timestamps | Weekly | Alex Rivera (sample) |
| M5 | Deficiency on day 0 | Share of incomplete claims whose deficiency email goes out the same day | about 10% (est.) | at least 95% | ClaimPilot | Weekly | Chris Walker (sample) |
| M6 | Reviewer override rate | Share of reviewed fields changed by the reviewer | n/a | tracked; investigated if above 30% for a field | Workbench | Weekly | Paddy |
| M7 | Cost per claim (run) | Model + infrastructure cost per claim | n/a | at most $0.05 model and OCR (NFR-12) | Telemetry + cloud bill | Monthly | Maddy |
| M8 | Reviewer satisfaction | "ClaimPilot helps me do my job" (1-5) | n/a | at least 4.0 | Survey in weeks 4 and 8 | Twice | Alex Rivera (sample) |

## Acceptance criteria for pilot exit (all must hold over the last 4 weeks of the pilot)
1. M1 at most 5.0 minutes and M3 at most 1.5%.
2. M4 p90 at most 1.0 business day.
3. No open severity 1 or 2 defects; no data-protection incident.
4. M8 at least 4.0 with at least 12 of 16 assistants responding.

Measurement rules: CMH QA measures M3, not PaddyMaddy; numbers are reported with the sample size; a metric that is not
measured for a week is reported as "not measured", never estimated.
