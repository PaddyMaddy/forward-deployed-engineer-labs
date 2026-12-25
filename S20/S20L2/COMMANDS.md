# Building a ReAct Agent Loop with Planning: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Run

```bash
python agent_loop.py
```

Change the goal near the end of `agent_loop.py` twice and run it again each time:
1. Set the time to `2026-11-30 18:00`.
2. Set the time back to `14:30` and ask about `INC0099999`.

```bash
python agent_loop.py
pytest -q
```

## 2. With a provider (optional)

```bash
pip install openai anthropic
$env:OPENAI_API_KEY="<your key>"
python agent_loop.py --provider openai
$env:ANTHROPIC_API_KEY="<your key>"
python agent_loop.py --provider anthropic
```
