# Human approval, audit trail and simulated writes

## Approval
Every write tool call stops at a LangGraph `interrupt()` with the exact tool and arguments. The run is saved by the
checkpointer (InMemorySaver in the lab; a durable saver such as SQLite or Postgres in production) and resumes with
`Command(resume={"approved": true/false, "by": "<name>"})`. No decision = rejected. The service account still needs
ALLOW_WRITES=true: approval and permission are two separate locks.

## Audit trail (agent/audit.py)
Append-only JSON lines: proposal, decision (who, approved or not), write (result). Each line carries the hash of the
previous line; `python -m agent.audit verify` detects any line that was edited, inserted or deleted inside the file (a cut at the end needs the last hash kept elsewhere). Ship the file to WORM
storage (for example S3 Object Lock) in production.

## Read-only sandboxes: simulate the write path, and say so
The SAP Business Accelerator Hub sandbox accepts reads only. `request_delivery_unblock` therefore runs in
SAP_WRITE_MODE=simulate by default: it reads the order, checks there is a block, records the exact PATCH it would
send (with If-Match and the CSRF token step) in out/sap-simulated-writes.jsonl, and the agent's answer starts that
part with SIMULATED. SAP_WRITE_MODE=live against the sandbox fails with "SAP 405 ... read-only", by design.
