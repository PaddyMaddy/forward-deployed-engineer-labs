import tomllib
from pathlib import Path

import yaml
from fastapi.testclient import TestClient

from api.main import app
from triage_core import classify

ROOT = Path(__file__).parent.parent
c = TestClient(app)


def test_classify():
    t = classify("My laptop battery is swelling")
    assert (t.queue, t.priority) == ("Hardware", 1)
    assert classify("When is the town hall?").queue == "Inquiry"


def test_api_health_and_token(monkeypatch):
    assert c.get("/health").json() == {"status": "ok", "platform": "local"}
    assert c.post("/triage", json={"text": "VPN drops on home wifi"}).json()["queue"] == "Network"
    monkeypatch.setenv("TRIAGE_API_TOKEN", "sample-token-for-tests")
    assert c.post("/triage", json={"text": "VPN drops on home wifi"}).status_code == 401
    ok = c.post("/triage", json={"text": "VPN drops on home wifi"}, headers={"Authorization": "Bearer sample-token-for-tests"})
    assert ok.status_code == 200 and ok.json()["priority"] == 2


def test_render_blueprint():
    svc = yaml.safe_load((ROOT / "render.yaml").read_text())["services"][0]
    assert svc["startCommand"].endswith("--port $PORT") and svc["healthCheckPath"] == "/health"
    assert "autoDeploy" not in svc and svc["autoDeployTrigger"] == "commit"
    assert {"key": "TRIAGE_API_TOKEN", "sync": False} in svc["envVars"]


def test_hugging_face_space_front_matter():
    front = yaml.safe_load((ROOT / "hf-space" / "README.md").read_text(encoding="utf-8").split("---")[1])
    assert front["sdk"] == "gradio" and front["app_file"] == "app.py" and front["sdk_version"] == "6.32.0"


def test_replit_and_railway_configs():
    rep = tomllib.loads((ROOT / ".replit").read_text())
    assert rep["deployment"]["deploymentTarget"] == "cloudrun" and rep["ports"][0]["localPort"] == 8000
    rail = (ROOT / ".railway" / "railway.ts").read_text()
    assert 'healthcheck: "/health"' in rail and "--port $PORT" in rail and "preserve()" in rail
