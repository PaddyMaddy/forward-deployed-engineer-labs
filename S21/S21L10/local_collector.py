"""A local stand-in for the LangSmith ingest API, for offline practice: the LangSmith SDK sends its traces here
(set LANGSMITH_ENDPOINT=http://127.0.0.1:8085) and every run is saved to traces/runs.jsonl for trace_report.py.
It is NOT LangSmith: no UI, no evaluation, no retention. With a real LangSmith key, leave LANGSMITH_ENDPOINT unset.
Run: python local_collector.py [port]"""
import json
import sys
from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request

OUT = Path(__file__).parent / "traces" / "runs.jsonl"
app = FastAPI(title="Local trace sink (LangSmith-compatible subset)")


@app.get("/info")
def info():
    return {"version": "local", "instance_flags": {"zstd_compression_enabled": False},
            "batch_ingest_config": {"use_multipart_endpoint": True, "size_limit": 100, "size_limit_bytes": 20_971_520,
                                    "scale_up_qsize_trigger": 1000, "scale_up_nthreads_limit": 1, "scale_down_nempty_trigger": 4}}


@app.post("/runs/multipart")
async def multipart(request: Request):
    form = await request.form()
    runs: dict[str, dict] = {}
    for key, value in form.multi_items():                  # "post.<id>", "post.<id>.inputs", "patch.<id>.outputs", ...
        parts = key.split(".")
        op, run_id, field = parts[0], parts[1], (parts[2] if len(parts) > 2 else None)
        data = json.loads(await value.read() if hasattr(value, "read") else value)
        run = runs.setdefault(run_id, {"op": op, "id": run_id})
        run.update({field: data} if field else data)
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("a", encoding="utf-8") as fh:
        for run in runs.values():
            fh.write(json.dumps(run) + "\n")
    print(f"received {len(runs)} run event(s)", flush=True)
    return {}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[1]) if len(sys.argv) > 1 else 8085, log_level="warning")
