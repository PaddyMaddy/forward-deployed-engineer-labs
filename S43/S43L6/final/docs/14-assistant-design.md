# Card-operations assistant: design

- Users: card-operations staff answering customer questions about interest.
- Graph (LangGraph): route -> lookup_interest | lookup_account | search_policy | refuse -> answer.
- Data: only the new service's read endpoints and three project documents. No database access, no customer PII
  beyond the last four card digits, no write tools at all: write requests get a ticket answer.
- Model: FakeLLM (deterministic) in the lab; a real chat model implements the same route()/write() methods.
- Evals: assistant/evals.jsonl (9 cases: interest explanations, summary, policy, refusal, not found, out of scope);
  run on every change; target 100% on these, plus a weekly sample of real questions reviewed by the team lead.
