# Acceptance criteria for the mini-lab (all must hold)

1. 50 parallel deliveries of one webhook-id store exactly one event; 49 are answered 200 "duplicate".
2. The same webhook-id with a different body is refused with 409, never silently accepted.
3. Two workers racing for one event: exactly one gets it; the incident gets exactly one work note.
4. A worker that crashes after writing the note but before recording "done" does not cause a second note:
   the lease expires, another worker takes over, finds the [evt:<id>] marker and skips.
5. ServiceNow down: retries after 2 s, 4 s, then the event is "dead" and visible in /admin/events?status=dead; replay works.
6. An SQS transport that delivers a message twice ends up with one inbox row.
7. `pytest -q` passes (8 tests); `newman run` of the Postman collection passes (4 assertions).

Design notes
- The inbox table is the single source of truth. Redis SET NX is a fine fast filter, but on its own it forgets
  (TTL, eviction, failover); the database primary key does not.
- "Exactly once" is not something the network gives you: at-least-once delivery + an idempotent consumer
  + an idempotent side effect = effectively once.
- With several hosts, run the same SQL on PostgreSQL and claim with SELECT ... FOR UPDATE SKIP LOCKED.
