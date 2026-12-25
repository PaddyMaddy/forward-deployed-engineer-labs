# Model answer

One way to solve the task at the end of the video. Try it yourself first, then compare.
To run it, copy the files of this folder over a copy of `final/`, then use the commands below.

## What changes
- `config/service-accounts.yaml`: the fields the new tool may read, added first.
- `servers/sap_mcp.py`: `list_blocked_orders`, read-only. It selects only those fields and keeps the orders with a delivery block reason. It looks at the customer's first 50 orders; for more, page through them.
- `config/limits.yaml`: the SAP burst is 2.
- `tests/test_servers.py`: order 5001 is found, only allowed fields come back, and the third quick call is refused.

```bash
pytest -q
```

Set the burst back to 5 before the next lecture: the agent there makes several SAP calls in a row.
