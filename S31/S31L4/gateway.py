"""Strangler-fig gateway: one front door; each route goes to the legacy monolith or to the new service.
A route with a flag goes to the new service only for allow-listed users or a stable percentage of users
(hash of the user id, so the same user always lands on the same side), and falls back to legacy otherwise.
Every response carries X-Served-By so you can see where it went.

Run: python gateway.py --port 8100      (routes in config/routes.json; GET /_routes shows the live table)
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

import httpx
from fastapi import FastAPI, Request, Response

CONFIG = Path(os.getenv("ROUTES_FILE", Path(__file__).parent / "config" / "routes.json"))
app = FastAPI(title="PaddyMaddy strangler gateway")
app.state.cfg = json.loads(CONFIG.read_text())
app.state.clients = {}
HOP = {"host", "content-length", "connection", "transfer-encoding"}


def bucket(user: str) -> int:
    return int(hashlib.sha256(user.encode()).hexdigest(), 16) % 100


def flag_on(cfg: dict, name: str, user: str) -> bool:
    f = cfg["flags"].get(name, {})
    return bool(f.get("enabled")) and (user in f.get("allow_users", []) or bucket(user) < f.get("percent", 0))


def choose(cfg: dict, path: str, user: str) -> str:
    for r in cfg["routes"]:
        if path.startswith(r["prefix"]):
            if "flag" in r and not flag_on(cfg, r["flag"], user):
                return "legacy"
            return r["to"]
    return "legacy"


def client(name: str) -> httpx.AsyncClient:
    if name not in app.state.clients:
        app.state.clients[name] = httpx.AsyncClient(base_url=app.state.cfg["upstreams"][name], timeout=10)
    return app.state.clients[name]


@app.get("/_routes")
def routes():
    return app.state.cfg


@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy(path: str, request: Request):
    user = request.headers.get("X-User", "anonymous")
    target = choose(app.state.cfg, "/" + path, user)
    upstream = await client(target).request(request.method, "/" + path, params=request.query_params,
                                            content=await request.body(),
                                            headers={k: v for k, v in request.headers.items() if k.lower() not in HOP})
    headers = {k: v for k, v in upstream.headers.items() if k.lower() not in HOP}
    headers["X-Served-By"] = target
    return Response(upstream.content, upstream.status_code, headers)


if __name__ == "__main__":
    import uvicorn
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8100
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
