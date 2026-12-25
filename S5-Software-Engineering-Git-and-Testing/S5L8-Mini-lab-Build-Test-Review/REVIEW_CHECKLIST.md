# Code review checklist (use on every pull request)
1. Does the change do what the ticket asks, and nothing else?
2. Are inputs validated at the edge (Pydantic models, status codes for bad input)?
3. Is there a test for the new behavior and for the failure path?
4. Any secret, key, token or customer data in code, tests or logs?
5. Error messages useful to the on-call engineer?
6. Version bumped and CHANGELOG updated when behavior changes?
