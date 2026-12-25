# Model answer

One way to solve the task at the end of the video. Try it yourself first, then compare.
To run it, copy the files of this folder over a copy of `final/`, then use the commands below.

## What changes
- `agent/planner.py`: a question with "blocked" and a customer calls `get_business_partner`, and the answer gives the name and the blocked flag.
- `agent/graph.py`: the write node looks at the result, so a refused write has the status `failed`, and the trace prints it.
- `tests/test_agent.py`: two phrasings of the question, and the status of a refused write.

```bash
python -m agent.graph "Is customer 1000123 blocked?"
python -m agent.graph "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?"
pytest -q
```

The second command runs without ALLOW_WRITES, so its trace shows `WRITE create_incident -> failed`.
