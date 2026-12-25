"""The manifest checker finds the classic mistakes before kubectl apply does."""
import copy
from pathlib import Path

import check_manifests as cm

ROOT = Path(__file__).resolve().parents[1]


def objs():
    return cm.render(ROOT / "k8s")


def test_k8s_folder_is_clean():
    o = objs()
    assert cm.check(o) == []
    assert [x["kind"] for _, x in o] == ["Namespace", "ConfigMap", "Deployment", "Service", "GatewayClass", "Gateway", "HTTPRoute"]


def test_examples_are_valid_next_to_the_app():
    extra = [(f"examples/{p.name}", d) for p in sorted((ROOT / "k8s" / "examples").glob("*.yaml")) for d in cm._docs(p)]
    assert cm.check(objs() + extra) == []
    assert {d["kind"] for _, d in extra} == {"Pod", "Secret", "Ingress"}


def find(o, kind):
    return next(x for _, x in o if x["kind"] == kind)


def test_wrong_service_selector_is_caught():
    o = copy.deepcopy(objs())
    find(o, "Service")["spec"]["selector"] = {"app.kubernetes.io/name": "triage"}
    assert any("matches no Pod or Deployment" in p for p in cm.check(o))


def test_wrong_target_port_is_caught():
    o = copy.deepcopy(objs())
    find(o, "Service")["spec"]["ports"][0]["targetPort"] = 8080
    assert any("targetPort 8080" in p for p in cm.check(o))


def test_route_to_a_missing_service_is_caught():
    o = copy.deepcopy(objs())
    find(o, "HTTPRoute")["spec"]["rules"][0]["backendRefs"][0]["name"] = "triage"
    assert any("backend Service triage not found" in p for p in cm.check(o))


def test_committed_secret_and_latest_tag_are_caught():
    o = copy.deepcopy(objs())
    o.append(("k8s/secret.yaml", {"apiVersion": "v1", "kind": "Secret", "metadata": {"name": "s", "namespace": "paddymaddy-ai"},
                                  "stringData": {"API_TOKEN": "value"}}))
    find(o, "Deployment")["spec"]["template"]["spec"]["containers"][0]["image"] = "paddymaddy/triage-api:latest"
    p = cm.check(o)
    assert any("Secret values are committed" in x for x in p) and any(":latest" in x for x in p)
