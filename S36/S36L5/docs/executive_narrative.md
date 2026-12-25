# ClaimPilot: executive summary for the steering committee (Dec 18, 2026)

**To:** Jordan Lee (COO), Avery Collins (Finance Controller) (sample). **From:** Maddy, Paddy (PaddyMaddy).

**Situation.** CMH registers 18,000 paper and PDF claims a month. Every claim is opened, checked and retyped by hand:
14 minutes of work, a median of 2.6 business days to registration, 6.5% of claims keyed wrongly.

**Complication.** The delay drives about 1,100 status calls a week and the cost of intake and rework is $168,750 a
month. Volume grows each year; hiring more assistants grows the cost and the error rate with it.

**Question.** Can AI take the retyping out of intake safely, within CMH's data-residency rules, and pay for itself?

**Answer.** Yes, in a staged way. ClaimPilot reads the documents, fills the fields, applies CMH's rules and registers
clean claims in CoreClaims; people review only the doubtful ones and every decision stays with CMH.
- Intake effort falls from 14.0 to about 4.0 minutes per claim; errors from 6.5% to at most 1.5%.
- Over 36 months: net benefit **$2,167,063**, payback in **month 12**, ROI **175.48%**, NPV at 10% $1,771,731.
- The model itself costs about $0.007 per claim; people time and integration, not tokens, drive the case.
- PHI stays in US regions under a signed BAA by Jan 15, 2027, or we self-host (ADR-0002).

**What we ask today.** Approve the PoC and pilot (SOW, one-time cost $382,510 including 15% contingency) with
three gates: PoC exit (Feb 5), go / no-go (Mar 17), pilot steering decision (May 20, 2027). Each gate can stop the work.

**What we will show you.** On Feb 5: 1,000 real past claims processed by ClaimPilot side by side with what your team
keyed, with every disagreement explained.
