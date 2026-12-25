# Mock round 1: problem decomposition (45 minutes)

## Prompt (as the interviewer reads it)
"A logistics company wants AI to answer 'where is my shipment?' for 2 million customers, across three legacy tracking
systems, in English and Hindi, by messaging app and web. Walk me through how you would approach it."

## A strong answer, step by step (what the model answer covers)
1. **Clarify** (5 min): volumes per channel, which system is the source of truth per shipment type, latency targets,
   what 'done' means (deflected contacts? CSAT?), data residency, who owns access to the messaging app's business interface.
2. **Decompose** (10 min): identity and shipment lookup; a tracking facade over the three systems; answer generation
   with status templates first and an LLM only for free-text questions; hand-off to agents; notifications.
3. **Risks first** (5 min): wrong shipment shown to the wrong person (authentication), stale data, hallucinated ETAs.
4. **Plan** (10 min): week 1-2 discovery and baseline; a pilot on one system and one channel; evals: lookup accuracy,
   wrong-person leaks = 0, deflection rate; then add systems behind the facade.
5. **Measure** (5 min): baseline contacts per shipment; target deflection; cost per conversation.
6. **Trade-offs said out loud** (5 min): templates vs LLM, build vs buy for the messaging integration, polling vs events from legacy.

## Rubric (1-4 each)
| Criterion | 1 | 4 |
|---|---|---|
| Clarifying questions | jumps to solution | asks about users, data, success and constraints first |
| Structure | list of technologies | components with clear jobs and interfaces |
| Risk thinking | none | names the top risks and how to test for them |
| Delivery plan | big bang | thin slice, evidence gates, expansion path |
| Communication | monologue | checks in, uses the whiteboard, summarizes |
