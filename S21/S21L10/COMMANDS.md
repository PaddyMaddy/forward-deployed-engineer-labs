# Tracing, Debugging and Cost-Tuning Agents with LangSmith: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Offline practice (two terminals)

```bash
python local_collector.py
$env:LANGSMITH_TRACING="true"; $env:LANGSMITH_ENDPOINT="http://127.0.0.1:8085"; $env:LANGSMITH_API_KEY="local-practice"; $env:LANGSMITH_DISABLE_RUN_COMPRESSION="true"
python agent.py --config A --buggy
python trace_report.py tree 1
python agent.py --config A
python agent.py --config B
python trace_report.py costs
```

## 2. With LangSmith

```bash
$env:LANGSMITH_TRACING="true"; $env:LANGSMITH_API_KEY="<your key>"; $env:LANGSMITH_AGENT_ID="paddymaddy-refunds"; $env:LANGSMITH_AGENT_ENVIRONMENT="local"
python agent.py --config A --buggy
```

## 3. Test

```bash
pytest -q
```
