"""The app behind nginx: shows which headers nginx passes on, so you can see the proxy working."""
import logging

from fastapi import FastAPI, Request

log = logging.getLogger("uvicorn.error")          # uvicorn already prints this logger
app = FastAPI(title="PaddyMaddy ticket API")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/whoami")
def whoami(request: Request):
    h = request.headers
    log.info("whoami request_id=%s", h.get("x-request-id"))   # same ID as in the proxy log
    return {"client_seen_by_app": request.client.host if request.client else None,
            "x_forwarded_for": h.get("x-forwarded-for"), "x_real_ip": h.get("x-real-ip"),
            "x_forwarded_proto": h.get("x-forwarded-proto"), "host": h.get("host"),
            "x_request_id": h.get("x-request-id")}
