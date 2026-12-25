# Incident drill: "the ticket API is down" (four faults, find them in order)

Paddy reports at 09:05: the ticket assistant shows "service unavailable". You have the lab VM, the logs in `data/`
and these tools: `triage.py`, `diagnose.sh`, `log_summary.sh`, `service_check.sh`.

| # | Fault (one at a time, in this order) | How to create it in your lab | What `triage.py` says |
|---|---|---|---|
| 1 | Wrong host name in the client config | use `https://tickets.paddymaddy.invalid/health` | FAIL layer=dns |
| 2 | Service listening on the wrong port | start `tls_servers.py`, call port 8450 | FAIL layer=tcp |
| 3 | Expired certificate | call `https://localhost:8444/` with `--ca certs/ca.crt` | FAIL layer=tls: certificate has expired |
| 4 | Upstream errors behind the proxy | read `data/nginx-access-sample.txt` with `log_summary.sh` | 502/504 on /api/search, 30 s and 60 s |

For each fault write in `findings.md`: symptom, the command that proved it, root cause, fix, how to prevent it.
