from pathlib import Path

import pytest

import check_deploy as cd

DEPLOY = Path(__file__).resolve().parents[1] / "deploy"


@pytest.mark.parametrize("overlay", ["kind", "aks", "eks"])
def test_every_overlay_passes_production_checks(overlay):
    objs = cd.render(DEPLOY / "overlays" / overlay)
    assert cd.check(objs, require_probes=True, require_resources=True) == []
    assert all(o["metadata"].get("namespace") == "paddymaddy-ai" for _, o in objs if o["kind"] != "Namespace")


def get(objs, kind):
    return next(o for _, o in objs if o["kind"] == kind)


def test_overlays_change_only_what_they_should():
    kind, aks, eks = (cd.render(DEPLOY / "overlays" / x) for x in ("kind", "aks", "eks"))
    assert get(kind, "HorizontalPodAutoscaler")["spec"]["minReplicas"] == 1
    assert get(aks, "HorizontalPodAutoscaler")["spec"]["maxReplicas"] == 20
    c = get(aks, "Deployment")["spec"]["template"]["spec"]["containers"][0]
    assert c["image"] == "paddymaddyacr.azurecr.io/ai-triage:1.0.0" and c["resources"]["requests"]["cpu"] == "500m"
    assert c["readinessProbe"]["httpGet"]["path"] == "/readyz"            # the patch merged, it did not replace
    assert get(eks, "Deployment")["spec"]["template"]["spec"]["containers"][0]["image"].endswith(".amazonaws.com/ai-triage:1.0.0")
    assert get(kind, "Deployment")["metadata"]["labels"]["app.kubernetes.io/part-of"] == "paddymaddy-triage"


def test_cluster_gatewayclass_is_valid():
    gc = cd._docs(DEPLOY / "cluster" / "gatewayclass.yaml")[0]
    assert gc["spec"]["controllerName"] == "gateway.envoyproxy.io/gatewayclass-controller"
