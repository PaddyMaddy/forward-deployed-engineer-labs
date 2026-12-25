# Deploy the AI Service to Kubernetes with Autoscaling: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match EKS/AKS, kind/minikube, kubectl as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Ship an AI service to Kubernetes the way a delivery team does: a model trained into the image, one kustomize base with per-environment overlays, probes, resources, autoscaling, a gateway route, and smoke and load tests.

## What's inside
| Folder / file | What it is |
|---|---|
| `service/` | The classifier (train.py), the API (main.py), sample tickets and the two-stage Dockerfile |
| `deploy/base/` | Every Kubernetes object once |
| `deploy/overlays/` | kind (laptop), aks and eks (cloud): only the differences |
| `deploy/cluster/` | GatewayClass for Envoy Gateway, once per cluster |
| `tools/` | check_deploy.py (offline render + checks), smoke_test.py, load.py |
| `tests/` | Model quality gate, API and overlay tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Pods, Deployments, Services, Ingress and Secrets on kind", "Health Probes, Resource Limits and Autoscaling"
- Docker Desktop (Windows / macOS) or Docker Engine (Linux) running
- kind v0.33+ and kubectl 1.37 installed (kind.sigs.k8s.io quick start); Helm 3 for Envoy Gateway
- Python 3.13 or later (run with CPython 3.13.18; 3.14 and 3.15 also supported by the packages pinned here) for the tests and helper scripts
- For the cloud part: an Azure or AWS account with a budget alert (see the lecture "Cloud Accounts with Budgets, and ServiceNow, SAP, Salesforce Sandboxes")

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Install Docker, kind, kubectl and Helm. For the cloud part: Azure CLI (or AWS CLI + eksctl) and a budget alert.

## Steps (same order as the video)
1. Train the model and run the tests.
2. Run the API locally and pass the smoke test.
3. Check every overlay offline with tools/check_deploy.py.
4. Build the image, load it into kind, install Envoy Gateway and metrics-server.
5. `kubectl apply -k deploy/overlays/kind`, look at the waiting pods, then create the Secret.
6. Smoke-test through the gateway, then load-test and watch the HPA.
7. Optional: the same base on AKS or EKS with its overlay.
8. Clean up the clusters.

## Expected output
```
trained ['access', 'billing', 'hardware', 'network', 'software'] on 120 tickets; cross-validated accuracy 0.933, macro F1 0.929
saved model/model.joblib

python tools/smoke_test.py http://127.0.0.1:8000
PASS GET /healthz -> 200 {"status":"ok"}
PASS GET /readyz -> 200 {"status":"ready"}
INFO model 1.0.0 accuracy 0.933 on pod local
PASS VPN keeps dropping in the Denver office  -> network (0.903)
PASS Locked out after the MFA reset           -> access (0.78)
PASS Laptop overheats during calls            -> hardware (0.913)
PASS Invoice PM-INV-1042 was charged twice    -> billing (0.988)
PASS Excel crashes when I open the report     -> software (0.939)
pods seen: {'local': 5}
SMOKE TEST PASSED
```

## Troubleshooting
- The pod restarts before the model has loaded -> The startup probe budget is too small for the model: raise failureThreshold x periodSeconds above the load time
- CreateContainerError: read-only file system -> readOnlyRootFilesystem is on: write temporary files to an emptyDir volume mounted at /tmp
- smoke_test.py gets 404 through the gateway -> The Host header must match the HTTPRoute hostname (triage.paddymaddy.local)
- AKS pods in ImagePullBackOff -> The cluster cannot pull from ACR: create it with --attach-acr or run `az aks update --attach-acr paddymaddyacr`

## Try it yourself
- Add a staging overlay with 2 replicas and a different hostname.
- Make train.py fail the build when accuracy drops below 0.85.
- Add a second model version and route 10 % of traffic to it with HTTPRoute backendRefs weights.

## What this lab covers
Ship an AI service to Kubernetes the way a delivery team does: a model trained into the image, one kustomize base with per-environment overlays, probes, resources, autoscaling, a gateway route, and smoke and load tests.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Train, test and run locally
2. Check the overlays offline
3. Deploy to kind
4. Smoke and load test through the gateway
5. AKS (optional, paid)
6. Clean up
7. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
