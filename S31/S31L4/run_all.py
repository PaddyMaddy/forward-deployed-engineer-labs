"""Start monolith (8101), invoice service (8102) and gateway (8100) together; Ctrl+C stops all.
    python run_all.py [--base 8100] [--no-gateway]      (--no-gateway: start gateway.py or nginx yourself)"""
import os
import subprocess
import sys
import time

base = int(sys.argv[sys.argv.index("--base") + 1]) if "--base" in sys.argv else 8100
env = {**os.environ, "LEGACY_URL": f"http://127.0.0.1:{base + 1}"}
procs = [subprocess.Popen([sys.executable, "-m", "uvicorn", "legacy_monolith:app", "--port", str(base + 1), "--log-level", "warning"], env=env),
         subprocess.Popen([sys.executable, "-m", "uvicorn", "invoice_service:app", "--port", str(base + 2), "--log-level", "warning"], env=env)]
if base != 8100:
    import json, pathlib, tempfile
    cfg = json.loads(pathlib.Path("config/routes.json").read_text())
    cfg["upstreams"] = {"legacy": f"http://127.0.0.1:{base + 1}", "invoices": f"http://127.0.0.1:{base + 2}"}
    tmp = pathlib.Path(tempfile.mkdtemp()) / "routes.json"
    tmp.write_text(json.dumps(cfg))
    env["ROUTES_FILE"] = str(tmp)
if "--no-gateway" not in sys.argv:
    procs.append(subprocess.Popen([sys.executable, "gateway.py", "--port", str(base)], env=env))
print(f"monolith :{base + 1}  invoice-service :{base + 2}  gateway :{base}", flush=True)
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    pass
finally:
    for p in procs:
        p.terminate()
