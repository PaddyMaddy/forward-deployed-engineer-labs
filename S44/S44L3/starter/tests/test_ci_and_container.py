import json
from pathlib import Path

import yaml

from tools.cve_gate import gate

ROOT = Path(__file__).resolve().parents[1]


def test_gate_fails_before_and_passes_after():
    before = json.loads((ROOT / "data/vulnerable-before-sample.json").read_text())
    ok, f = gate(before, "high")
    assert not ok and {x["package"] for x in f} == {"Newtonsoft.Json", "log4net"}
    assert gate(before, "critical")[0]
    assert gate(json.loads((ROOT / "data/vulnerable-after-sample.json").read_text()), "high") == (True, [])


def test_workflow_runs_tests_and_the_gate_before_pushing():
    wf = yaml.safe_load((ROOT / ".github/workflows/ci.yml").read_text())
    steps = [s.get("run", s.get("uses", "")) for s in wf["jobs"]["build-test"]["steps"]]
    assert any("dotnet test" in s for s in steps) and any("cve_gate.py" in s for s in steps)
    assert wf["jobs"]["image"]["needs"] == "build-test" and wf["permissions"]["id-token"] == "write"


def test_project_has_no_legacy_packages_and_no_system_web():
    proj = (ROOT / "src/eShop.Catalog.Web/eShop.Catalog.Web.csproj").read_text()
    assert "Newtonsoft.Json" not in proj and "log4net" not in proj and "<TargetFramework>net11.0<" in proj
    code = "".join(p.read_text() for p in (ROOT / "src").rglob("*.cs"))
    assert "System.Web" not in code and "HttpContext.Current" not in code


def test_dockerfile_is_multistage_and_non_root():
    d = (ROOT / "Dockerfile").read_text()
    assert d.count("FROM mcr.microsoft.com/dotnet/") == 2 and "USER $APP_UID" in d and "EXPOSE 8080" in d
