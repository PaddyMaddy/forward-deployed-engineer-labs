from pathlib import Path

import yaml

K8S = Path(__file__).resolve().parents[1] / "k8s"


def docs():
    return {p.relative_to(K8S).as_posix(): yaml.safe_load(p.read_text()) for p in K8S.rglob("*.yaml")}


def test_deployment_is_hardened():
    d = docs()["base/deployment.yaml"]["spec"]["template"]["spec"]
    assert d["securityContext"]["runAsNonRoot"] is True
    c = d["containers"][0]
    assert c["securityContext"]["readOnlyRootFilesystem"] is True and c["securityContext"]["allowPrivilegeEscalation"] is False
    assert {"requests", "limits"} <= set(c["resources"]) and "readinessProbe" in c and "livenessProbe" in c


def test_kustomization_lists_every_base_file_and_prod_pins_the_image():
    d = docs()
    base = set(d["base/kustomization.yaml"]["resources"])
    assert base == {p.split("/")[-1] for p in d if p.startswith("base/") and not p.endswith("kustomization.yaml")}
    assert d["overlays/prod/kustomization.yaml"]["images"][0]["newName"].endswith("/claims-api")
