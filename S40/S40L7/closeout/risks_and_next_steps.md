# Risks, lessons and next steps (close-out)

| Risk at scale | Why | Mitigation | Owner |
|---|---|---|---|
| Other regions have a different document mix (languages, hospitals) | Pilot was Denver and Austin | Measure wave 1 on the golden set extended with 200 regional claims | Paddy |
| Ramp slower than plan | Weeks 1-3 adoption 72-93% | Champions in each region; reviewer numbers shown weekly | Alex Rivera (sample) |
| Model or provider change | Seen in the drill | Pinned ids, nightly shadow eval, amount sanity rule | CMH IT (L2) + PaddyMaddy (L3) |

## Lessons
1. The biggest error source was a missing rule (net vs gross), not typing: discovery found it, rules fixed it.
2. The slice in the customer's tenant in week 6 exposed access and interface issues while they were cheap.
3. Evals on every change caught two regressions before users did.

## Next steps
| Step | When | Decision by |
|---|---|---|
| Scale-out wave 1 | May 24, 2027 | COO (today) |
| Phase 2 backlog: prior authorization (CMS-0057-F timeframes), claimant portal | Plan in June | Alex Rivera (sample) |
| Quarterly operations review (KPIs, model deprecation check, eval drift) | Aug 2027 | Casey Nguyen (sample) |
