"""Production checks: probes and resources everywhere, HPA wired to a cpu request, PDB selecting the app."""
import copy
from pathlib import Path

import check_manifests as cm

ROOT = Path(__file__).resolve().parents[1]


def test_production_checks_pass():
    o = cm.render(ROOT / "k8s")
    assert cm.check(o, require_probes=True, require_resources=True) == []
    assert {x["kind"] for _, x in o} >= {"Deployment", "HorizontalPodAutoscaler", "PodDisruptionBudget"}


def test_hpa_without_cpu_request_is_caught():
    o = copy.deepcopy(cm.render(ROOT / "k8s"))
    dep = next(x for _, x in o if x["kind"] == "Deployment")
    del dep["spec"]["template"]["spec"]["containers"][0]["resources"]["requests"]["cpu"]
    assert any("needs a cpu request" in p for p in cm.check(o))


def test_missing_probe_is_caught():
    o = copy.deepcopy(cm.render(ROOT / "k8s"))
    dep = next(x for _, x in o if x["kind"] == "Deployment")
    del dep["spec"]["template"]["spec"]["containers"][0]["readinessProbe"]
    assert any("no readinessProbe" in p for p in cm.check(o, require_probes=True))


def test_oom_demo_is_valid_but_starved():
    pod = cm._docs(ROOT / "k8s" / "examples" / "oom-demo.yaml")[0]
    lim = pod["spec"]["containers"][0]["resources"]["limits"]["memory"]
    assert cm._mem_bytes(lim) < 300 * 2**20        # it asks for 300 MiB: OOMKilled on purpose
