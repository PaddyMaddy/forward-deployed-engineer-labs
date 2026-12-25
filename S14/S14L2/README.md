# Pods, Deployments, Services, Ingress and Secrets on kind: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match kind/minikube, kubectl as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Run a small AI API on a local Kubernetes cluster and learn what each core object adds: Pod, Deployment, ConfigMap, Secret, Service and HTTP routing with Gateway API.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/` | The triage API, its Dockerfile and image requirements |
| `k8s/` | The manifests applied in the video, in order (00 to 05) |
| `k8s/examples/` | A bare Pod, a placeholder Secret manifest and the classic Ingress version of the route |
| `kind-config.yaml` | The kind cluster: 1 control plane, 2 workers |
| `check_manifests.py` | Offline checker: run it before every kubectl apply |
| `tests/` | Tests for the API and the manifests |
| `requirements.txt` | Packages for the tests and checker |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Putting nginx in Front of an App as a Reverse Proxy" (Docker basics) and FastAPI service
- Docker Desktop (Windows / macOS) or Docker Engine (Linux) running
- kind v0.33+ and kubectl 1.37 installed (kind.sigs.k8s.io quick start); Helm 3 for Envoy Gateway
- Python 3.13 or later (run with CPython 3.13.18; 3.14 and 3.15 also supported by the packages pinned here) for the tests and helper scripts

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Install Docker, kind, kubectl and Helm (links in the kind quick start); start Docker.

## Steps (same order as the video)
1. Run the tests and `python check_manifests.py k8s`.
2. Create the kind cluster and load the image.
3. Apply the bare Pod, delete it, and see that nothing brings it back.
4. Create the Secret from the command line, apply the files 00 to 03 in k8s/, and delete a Deployment pod to watch it heal.
5. Port-forward the Service and call /triage with the token.
6. Install Envoy Gateway, apply the Gateway and HTTPRoute, and call the API through the gateway.
7. Delete the cluster.

## Expected output
```
python check_manifests.py k8s
00-namespace.yaml                  Namespace                paddymaddy-ai
01-configmap.yaml                  ConfigMap                triage-config
02-deployment.yaml                 Deployment               triage-api       replicas=2 image=paddymaddy/triage-api:1.0.0
03-service.yaml                    Service                  triage-api
04-gateway.yaml                    GatewayClass             eg
04-gateway.yaml                    Gateway                  triage-gw
05-httproute.yaml                  HTTPRoute                triage-route
OK: 7 objects checked in k8s, 0 problem(s)

curl ... /triage  (the pod name will differ)
{"queue":"network","confidence":0.7,"model":"keyword-v1","pod":"triage-api-7c9f8d6b5-x2kqp"}
```

## Troubleshooting
- Pods stay in ErrImagePull / ImagePullBackOff -> kind cannot pull a local image: run `kind load docker-image paddymaddy/triage-api:1.0.0 --name paddymaddy` (and keep imagePullPolicy IfNotPresent)
- Pods stuck in CreateContainerConfigError -> The Secret triage-secrets does not exist yet: create it, then `kubectl -n paddymaddy-ai rollout restart deploy/triage-api`
- curl through the Service hangs or 'connection refused' -> Run `kubectl -n paddymaddy-ai get endpointslices`: empty means the Service selector does not match the pod labels (check_manifests.py catches this)
- 401 from /triage -> Send `Authorization: Bearer <token>` with the value stored in the Secret
- HTTPRoute shows Accepted False -> The Gateway name in parentRefs or the namespace is wrong; `kubectl describe httproute triage-route -n paddymaddy-ai`

## Try it yourself
- Change MODEL_NAME in the ConfigMap, `kubectl rollout restart` the Deployment and check /version.
- Scale to 4 replicas with `kubectl scale` and call /triage a few times: different pods answer.
- Add a second HTTPRoute rule that sends /v2 to a new Service.

## What this lab covers
Run a small AI API on a local Kubernetes cluster and learn what each core object adds: Pod, Deployment, ConfigMap, Secret, Service and HTTP routing with Gateway API.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Tests and offline checks
2. Cluster and image
3. A bare Pod first
4. Secret, Deployment, Service
5. Call the API through the Service
6. Gateway API with Envoy Gateway
7. Clean up
8. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
