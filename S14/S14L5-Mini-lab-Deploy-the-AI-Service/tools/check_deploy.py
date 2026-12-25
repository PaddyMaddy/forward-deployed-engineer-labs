"""Offline checks for Kubernetes manifests (no cluster needed): catch the mistakes that otherwise show up as
Pending pods, empty Service endpoints or a route that returns 404 / 500.

  python check_deploy.py deploy/base                      # every *.yaml in the folder
  python check_deploy.py deploy/overlays/kind     # a kustomize folder: base + patches + images, rendered in memory
  options: --require-probes  --require-resources  --quiet

It understands a useful subset of kustomize (resources, namespace, images, patches with a path, labels); for
the real thing use `kubectl kustomize <dir>`. Exit code 1 when a problem is found.
"""
from __future__ import annotations

import copy
import re
import sys
from pathlib import Path

import yaml

KINDS_WITH_PODS = {"Deployment", "StatefulSet", "DaemonSet", "Job"}


def _merge(base, patch):
    """Strategic-merge-like: dicts merge, lists of dicts with 'name' merge by name, everything else is replaced."""
    if isinstance(base, dict) and isinstance(patch, dict):
        out = dict(base)
        for k, v in patch.items():
            out[k] = _merge(base.get(k), v) if k in base else copy.deepcopy(v)
        return out
    if isinstance(base, list) and isinstance(patch, list) and all(isinstance(x, dict) and "name" in x for x in base + patch):
        out = [copy.deepcopy(x) for x in base]
        for p in patch:
            hit = next((i for i, x in enumerate(out) if x["name"] == p["name"]), None)
            if hit is None:
                out.append(copy.deepcopy(p))
            else:
                out[hit] = _merge(out[hit], p)
        return out
    return copy.deepcopy(patch)


def _docs(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as fh:
        return [d for d in yaml.safe_load_all(fh) if d]


def render(folder: Path) -> list[tuple[str, dict]]:
    """Return (source, object) pairs for a plain folder or a kustomize folder."""
    kfile = folder / "kustomization.yaml"
    if not kfile.exists():
        return [(str(p.relative_to(folder)), d) for p in sorted(folder.glob("*.yaml")) for d in _docs(p)]
    k = yaml.safe_load(kfile.read_text(encoding="utf-8")) or {}
    objs: list[tuple[str, dict]] = []
    for r in k.get("resources", []):
        target = (folder / r).resolve()
        if target.is_dir():
            objs += [(f"{r}/{s}", o) for s, o in render(target)]
        elif target.exists():
            objs += [(r, d) for d in _docs(target)]
        else:
            raise FileNotFoundError(f"{kfile}: resource not found: {r}")
    for p in k.get("patches", []):
        for patch in _docs(folder / p["path"]):
            hits = [o for _, o in objs if o.get("kind") == patch.get("kind") and o["metadata"]["name"] == patch["metadata"]["name"]]
            if not hits:
                raise ValueError(f"{kfile}: patch {p['path']} matches no object ({patch.get('kind')}/{patch['metadata']['name']})")
            for o in hits:
                merged = _merge(copy.deepcopy(o), patch)
                o.clear()
                o.update(merged)
    if "namespace" in k:
        for _, o in objs:
            if o.get("kind") not in ("Namespace", "GatewayClass", "ClusterRole", "ClusterRoleBinding"):
                o["metadata"]["namespace"] = k["namespace"]
    for img in k.get("images", []):
        for _, o in objs:
            for c in _containers(o):
                name, _, _tag = c.get("image", "").partition(":")
                if name == img["name"]:
                    c["image"] = f"{img.get('newName', name)}:{img.get('newTag', _tag or 'latest')}"
    for lab in k.get("labels", []):
        for _, o in objs:
            o["metadata"].setdefault("labels", {}).update(lab.get("pairs", {}))
    return objs


def _containers(o: dict) -> list[dict]:
    spec = o.get("spec", {})
    if o.get("kind") == "Pod":
        return spec.get("containers", [])
    if o.get("kind") in KINDS_WITH_PODS:
        return spec.get("template", {}).get("spec", {}).get("containers", [])
    return []


def _pod_labels(o: dict) -> dict:
    if o.get("kind") == "Pod":
        return o["metadata"].get("labels", {})
    return o.get("spec", {}).get("template", {}).get("metadata", {}).get("labels", {})


def _cpu_milli(q: str | int | float) -> float:
    q = str(q)
    return float(q[:-1]) if q.endswith("m") else float(q) * 1000


_MEM = {"Ki": 2**10, "Mi": 2**20, "Gi": 2**30, "K": 10**3, "M": 10**6, "G": 10**9}


def _mem_bytes(q: str | int) -> float:
    m = re.fullmatch(r"(\d+(?:\.\d+)?)([KMG]i?)?", str(q))
    if not m:
        raise ValueError(f"bad memory quantity {q!r}")
    return float(m.group(1)) * _MEM.get(m.group(2) or "", 1)


def check(objs: list[tuple[str, dict]], require_probes=False, require_resources=False) -> list[str]:
    problems: list[str] = []
    by_kind: dict[str, list[dict]] = {}
    for src, o in objs:
        for key in ("apiVersion", "kind", "metadata"):
            if key not in o:
                problems.append(f"{src}: missing {key}")
        if "metadata" in o and not o["metadata"].get("name"):
            problems.append(f"{src}: metadata.name is empty")
        by_kind.setdefault(o.get("kind", "?"), []).append(o)
    names = {(o["kind"], o["metadata"].get("namespace"), o["metadata"]["name"]) for _, o in objs}
    created_outside = {"triage-secrets"}  # Secrets created with kubectl, never committed

    for src, o in objs:
        kind, meta = o.get("kind"), o.get("metadata", {})
        ns, name = meta.get("namespace"), meta.get("name")
        where = f"{src} {kind}/{name}"
        if kind in KINDS_WITH_PODS:
            sel = o["spec"].get("selector", {}).get("matchLabels", {})
            labels = _pod_labels(o)
            if not sel or any(labels.get(k) != v for k, v in sel.items()):
                problems.append(f"{where}: selector {sel} does not match template labels {labels}")
        for c in _containers(o):
            image = c.get("image", "")
            if ":" not in image or image.endswith(":latest"):
                problems.append(f"{where}: container {c['name']} uses an untagged or :latest image ({image})")
            for e in c.get("envFrom", []):
                ref = e.get("configMapRef", {}).get("name")
                if ref and ("ConfigMap", ns, ref) not in names:
                    problems.append(f"{where}: envFrom ConfigMap {ref} not found")
            for e in c.get("env", []):
                sk = e.get("valueFrom", {}).get("secretKeyRef")
                if sk and ("Secret", ns, sk["name"]) not in names and sk["name"] not in created_outside:
                    problems.append(f"{where}: Secret {sk['name']} not found")
            if require_probes and kind != "Pod":
                for p in ("readinessProbe", "livenessProbe"):
                    if p not in c:
                        problems.append(f"{where}: container {c['name']} has no {p}")
            res = c.get("resources", {})
            if require_resources and kind != "Pod":
                for part in ("requests", "limits"):
                    if "memory" not in res.get(part, {}):
                        problems.append(f"{where}: container {c['name']} has no memory {part}")
                if "cpu" not in res.get("requests", {}):
                    problems.append(f"{where}: container {c['name']} has no cpu request")
            rq, lm = res.get("requests", {}), res.get("limits", {})
            if "cpu" in rq and "cpu" in lm and _cpu_milli(rq["cpu"]) > _cpu_milli(lm["cpu"]):
                problems.append(f"{where}: cpu request {rq['cpu']} is above the limit {lm['cpu']}")
            if "memory" in rq and "memory" in lm and _mem_bytes(rq["memory"]) > _mem_bytes(lm["memory"]):
                problems.append(f"{where}: memory request {rq['memory']} is above the limit {lm['memory']}")
        if kind == "Service":
            sel = o["spec"].get("selector", {})
            targets = [w for w in by_kind.get("Deployment", []) + by_kind.get("Pod", [])
                       if w["metadata"].get("namespace") == ns and sel and all(_pod_labels(w).get(k) == v for k, v in sel.items())]
            if not targets:
                problems.append(f"{where}: selector {sel} matches no Pod or Deployment (the Service would have no endpoints)")
            for p in o["spec"].get("ports", []):
                tp = p.get("targetPort", p.get("port"))
                for t in targets:
                    ports = [cp for c in _containers(t) for cp in c.get("ports", [])]
                    ok = any(cp.get("name") == tp for cp in ports) if isinstance(tp, str) else any(cp.get("containerPort") == tp for cp in ports)
                    if not ok:
                        problems.append(f"{where}: targetPort {tp} is not a container port of {t['metadata']['name']}")
        if kind == "HTTPRoute":
            for rule in o["spec"].get("rules", []):
                for b in rule.get("backendRefs", []):
                    svc = next((s for s in by_kind.get("Service", []) if s["metadata"]["name"] == b["name"] and s["metadata"].get("namespace") == ns), None)
                    if svc is None:
                        problems.append(f"{where}: backend Service {b['name']} not found")
                    elif b.get("port") not in [p["port"] for p in svc["spec"]["ports"]]:
                        problems.append(f"{where}: backend port {b.get('port')} not on Service {b['name']}")
            for pr in o["spec"].get("parentRefs", []):
                if ("Gateway", ns, pr["name"]) not in names:
                    problems.append(f"{where}: parent Gateway {pr['name']} not found")
        if kind == "Ingress":
            for r in o["spec"].get("rules", []):
                for p in r.get("http", {}).get("paths", []):
                    s = p["backend"]["service"]["name"]
                    if ("Service", ns, s) not in names:
                        problems.append(f"{where}: backend Service {s} not found")
        if kind == "HorizontalPodAutoscaler":
            ref = o["spec"]["scaleTargetRef"]
            target = next((d for d in by_kind.get(ref["kind"], []) if d["metadata"]["name"] == ref["name"] and d["metadata"].get("namespace") == ns), None)
            if target is None:
                problems.append(f"{where}: scaleTargetRef {ref['kind']}/{ref['name']} not found")
            else:
                if any("cpu" not in c.get("resources", {}).get("requests", {}) for c in _containers(target)):
                    problems.append(f"{where}: CPU utilisation needs a cpu request on every container of {ref['name']}")
            if o["spec"].get("minReplicas", 1) > o["spec"]["maxReplicas"]:
                problems.append(f"{where}: minReplicas is above maxReplicas")
        if kind == "PodDisruptionBudget":
            sel = o["spec"].get("selector", {}).get("matchLabels", {})
            if not any(all(_pod_labels(d).get(k) == v for k, v in sel.items()) for d in by_kind.get("Deployment", [])):
                problems.append(f"{where}: selector {sel} matches no Deployment")
        if kind == "Secret" and not src.endswith(".example.yaml") and (o.get("data") or o.get("stringData")):
            problems.append(f"{where}: Secret values are committed in a manifest; create the Secret with kubectl or a secret store")
    return problems


def summary(objs: list[tuple[str, dict]]) -> list[str]:
    out = []
    for src, o in objs:
        extra = ""
        if o.get("kind") in KINDS_WITH_PODS:
            extra = f"replicas={o['spec'].get('replicas', 1)} image={_containers(o)[0].get('image')}"
        elif o.get("kind") == "HorizontalPodAutoscaler":
            m = o["spec"].get("metrics", [{}])[0].get("resource", {})
            extra = f"{o['spec'].get('minReplicas', 1)}-{o['spec']['maxReplicas']} replicas, {m.get('name')} {m.get('target', {}).get('averageUtilization')}%"
        out.append(f"{src:<34} {o.get('kind', '?'):<24} {o['metadata']['name']:<16} {extra}".rstrip())
    return out


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    folder = Path(args[0] if args else "k8s")
    objs = render(folder)
    if "--quiet" not in argv:
        print("\n".join(summary(objs)))
    problems = check(objs, "--require-probes" in argv, "--require-resources" in argv)
    for p in problems:
        print("PROBLEM", p)
    print(f"{'OK' if not problems else 'FAILED'}: {len(objs)} objects checked in {folder}, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
