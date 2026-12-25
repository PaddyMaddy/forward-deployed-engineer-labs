# GenAI architecture review checklist (agents, RAG, APIs)

Use it before build starts and again before go-live. Each question needs an answer with evidence (a file, a test, a
number), not "yes". Findings go into the review findings CSV with severity, owner and due date.

## 1. Problem and value
- [ ] Is the business metric the AI is meant to move written down with a baseline and a target?
- [ ] Is there a non-AI fallback (manual path) and is it still staffed during the pilot?

## 2. Model and hosting
- [ ] Which model ids are pinned, and what is the plan when a model is deprecated?
- [ ] Where is data processed and stored? Is there a BAA where PHI is involved, and is it in the contract (data location, no training on customer data)?
- [ ] Is there a documented escalation or fallback model, and is it covered by the same evals?

## 3. Prompts and outputs
- [ ] Are prompts versioned and is every output stored with its prompt version and model id?
- [ ] Is output validated against a schema? What happens on a schema failure?
- [ ] Are confidence or uncertainty signals used to route work to people?

## 4. Agents and tools
- [ ] For each agent: which tools, read or write, which data scope, which limits (tokens, time, tool calls)?
- [ ] Can any model output trigger a write to a system of record without deterministic checks or a person?
- [ ] What does each agent do when a limit is hit?

## 5. Retrieval (RAG)
- [ ] What is the chunking unit and does it match how people cite the source (clause, section)?
- [ ] Do answers cite sources, and is "not found" a tested behavior?
- [ ] How is the index refreshed when documents change, and who owns that?

## 6. APIs and integration
- [ ] Is there an OpenAPI contract, with idempotency for writes and a defined error format?
- [ ] What happens when each downstream system is slow or down (retries, circuit breaker, queue, incident)?
- [ ] Can a retry create a duplicate in a system of record?

## 7. Security and privacy
- [ ] How is prompt injection through documents or user text contained?
- [ ] Is personal data kept out of logs, traces and prompts beyond what is needed?
- [ ] Who can see what (roles), and how are secrets stored?

## 8. Evaluation
- [ ] Is there a golden set that represents production (messy scans, edge cases), with thresholds?
- [ ] Do evals run on every prompt or model change, and do they block a release?
- [ ] Are human corrections fed back into the eval set?

## 9. Operations and cost
- [ ] Are latency, error, escalation and cost per transaction monitored with alerts and owners?
- [ ] Has the peak load been tested?
- [ ] Is the cost per transaction known, with a budget alert?
