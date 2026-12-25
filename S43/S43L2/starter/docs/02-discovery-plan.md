# Discovery plan (weeks 1-2)

## Interviews
| Who (sample client roles) | When | We want to learn |
|---|---|---|
| Head of Card Operations (sponsor) | Day 1, 60 min | Goals, pains, what "done" means, decision makers |
| Card-operations team lead | Day 2, 60 min | Daily work, customer questions, reports used, workarounds |
| Mainframe batch lead | Day 2, 90 min | Batch schedule, run times, failures, JCL, restart procedures |
| COBOL developer | Day 3, 2 x 90 min | Code walkthrough: interest, posting, statements; known quirks |
| Risk and compliance | Day 4, 45 min | Rules that must not change, audit needs, data handling |
| Finance | Day 4, 30 min | Mainframe cost lines, what savings count |

## Questions we always ask
1. Which jobs or screens break most often, and what do you do when they do?
2. Which rules are "in the code only"? Who would know if a calculation were wrong?
3. What are the inputs and outputs of the nightly batch? Who reads each output?
4. What may never be down, and for how long can it be down?
5. What happened the last three times you changed the interest rules?

## Artifacts to request (day 1)
Source (COBOL, copybooks, JCL, PROCs, BMS, CSD), scheduler export, last 30 days of batch run times, incident history,
sample masked data for each file, operations run book, interest rate tables (disclosure groups).

## Coding-agent use in discovery (rules for the team)
- Agents may read the source and draft summaries; every claim goes into the notes only with a file and line reference we checked.
- No client data in prompts; source code only, inside the client-approved tool.
