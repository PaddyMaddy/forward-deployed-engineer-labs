# Agent design (LangGraph)

```
START -> plan -> act (read tools, then follow-up reads) -> [write if a write was proposed] -> answer -> END
              \-> answer (refusal)
```
- Tools come from the MCP servers (agent/hub.py discovers them and routes each call); the agent never calls a
  system's API directly.
- The planner proposes at most one write per question (create an incident, add a work note). In this lecture the
  write runs when the service account allows it; the next lecture puts a person in front of every write.
- Numbers and statuses in the answer come from tool results only; the planner formats, it does not invent.
- The planner is a deterministic stand-in (agent/planner.py) with the same interface a chat model with tool calling
  would implement, so the graph, tests and evals do not change when a real model is plugged in.
