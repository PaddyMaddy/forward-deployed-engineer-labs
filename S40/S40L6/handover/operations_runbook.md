# ClaimPilot operations runbook (v1.0, handed over Apr 16, 2027)

Owner: CMH Claims Applications (L2). PaddyMaddy L3 under the support retainer. Read with `support_model.md`.

## Daily checks (09:00, 10 minutes)
| Check | Where | Healthy |
|---|---|---|
| Claims routed yesterday vs received | Dashboard "Intake" | Difference 0, or explained by deficiency |
| Dead-letter queue | Service Bus explorer | 0 messages |
| Parked registrations | Dashboard "Registration" | 0 older than 1 hour |
| Escalation rate | Dashboard "AI" | 10-20% |
| Reconciliation of yesterday | `python tools/reconcile.py ...` (scheduled job) | RECONCILED |

## Routine tasks
| Task | When | How | Who |
|---|---|---|---|
| Update the compliance watch list | Weekly (Mon) | Replace `hospital_watchlist.csv` from compliance; pipeline reloads on restart; check one known NPI routes to review | L2 |
| Rotate CoreClaims WS-Security credential | Every 90 days | New secret version in Key Vault; adapters read the latest version; test one registration | L2 + CMH IT |
| Change a business rule | On request | Change request -> rule + test + rules version bump -> CI -> release | L3 |
| Change model or prompt version | Planned | Only after the eval gate passes on the golden set and the nightly shadow eval | L3 |
| Add a reviewer | On request | Assign app role "reviewer" in Entra ID; training video | L1 |

## Common alerts and first actions
| Alert | First action | Escalate |
|---|---|---|
| Review rate above 50% for 1 hour | Check low_confidence counts and the model endpoint status; compare with yesterday | L3 if not explained in 30 min |
| CoreClaims registration failures | Check CoreClaims status; claims park safely; one ServiceNow incident is open | CMH IT Applications |
| No claims routed for 20 minutes (business hours) | Check the mailbox poller and Graph permission expiry | L2 -> L3 |
| Amount sanity rule BR-17 firing more than usual | Possible model or OCR change: switch to manual if amounts look wrong; run the nightly eval now | Sev1 if confirmed |

## Kill switch and recovery
Manual mode: admin sets intake mode to manual (rollback plan steps). Return to auto only after shadow-mode check on 50 claims.
Dead-letter replay: `python tools/replay_dlq.py --dry-run` then without `--dry-run` (idempotent; external reference prevents duplicates).
