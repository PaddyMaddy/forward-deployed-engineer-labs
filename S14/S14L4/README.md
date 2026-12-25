# Health Probes, Resource Limits and Autoscaling: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match kubectl, EKS/AKS as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Probes, requests and limits, a PodDisruptionBudget and CPU autoscaling for an AI API, with a model that predicts what the autoscaler will do.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/` | The triage API (with a /work endpoint that burns CPU for the load test) |
| `k8s/` | Namespace, ConfigMap, Deployment with probes and resources, Service, HPA, PDB |
| `k8s/examples/oom-demo.yaml` | A pod that is OOMKilled on purpose |
| `hpa_math.py` | The HPA formula and policies on a load profile |
| `load.py` | Load generator |
| `check_manifests.py` | Offline checker (`--require-probes --require-resources`) |
| `tests/` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Pods, Deployments, Services, Ingress and Secrets on kind"
- Docker Desktop (Windows / macOS) or Docker Engine (Linux) running
- kind v0.33+ and kubectl 1.37 installed (kind.sigs.k8s.io quick start); Helm 3 for Envoy Gateway
- Python 3.13 or later (run with CPython 3.13.18; 3.14 and 3.15 also supported by the packages pinned here) for the tests and helper scripts

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Install Docker, kind and kubectl; start Docker. A cloud account is only needed for the optional AKS / EKS step.

## Steps (same order as the video)
1. Run the tests, the checker and `python hpa_math.py`.
2. Create the kind cluster, load the image, install metrics-server with the kind patch.
3. Apply k8s/ and watch readiness hold traffic during warm-up.
4. Break the liveness probe, watch the restarts, roll back.
5. Apply the OOM demo and read the pod's last state.
6. Run load.py through the Service and watch the HPA scale up and back down.
7. Optional: turn on node autoscaling on AKS or use EKS Auto Mode.

## Expected output
```
python hpa_math.py
target 60% of a 200m request, replicas 2-10, scale-down window 120 s
 time    load  cpu/pod  wants  replicas
   0s     20m       5%      2         2
  60s    900m     225%      8    2 -> 6
  75s    900m      75%      8    6 -> 8
 120s    900m      56%      8         8
 ...
 360s     20m       1%      2         8
 465s     20m       1%      2    8 -> 4
 525s     20m       2%      2    4 -> 2

kubectl get hpa triage-api -w   (your numbers will differ a little)
NAME         REFERENCE               TARGETS       MINPODS   MAXPODS   REPLICAS
triage-api   Deployment/triage-api   cpu: 3%/60%   2         10        2
triage-api   Deployment/triage-api   cpu: 225%/60% 2         10        6
triage-api   Deployment/triage-api   cpu: 56%/60%  2         10        8
```

## Troubleshooting
- HPA TARGETS shows <unknown>/60% -> metrics-server is not running or cannot reach the kubelets: on kind add `--kubelet-insecure-tls`; also every container needs a cpu request
- Pods never become Ready -> Readiness fails: `kubectl describe pod` shows the probe; check WARMUP_SECONDS and the /readyz path and port name
- RESTARTS keep climbing -> Liveness fails or the container is OOMKilled: `kubectl describe pod` (Last State) tells which
- No scale-down -> That is the stabilization window (120 s here, 300 s by default); wait, or lower it

## Try it yourself
- Change the cpu request to 100m and predict the new peak with `python hpa_math.py --request 100` before you test it.
- Add a memory metric to the HPA.
- Drain a node (`kubectl drain`) and see the PDB keep one replica serving.

## What this lab covers
Probes, requests and limits, a PodDisruptionBudget and CPU autoscaling for an AI API, with a model that predicts what the autoscaler will do.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Tests, checks and the HPA model
2. Cluster, image, metrics-server (kind)
3. Probes and limits
4. Autoscaling under load
5. Managed clusters (optional, needs a cloud account)
6. Clean up
7. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Azure Kubernetes Service cluster autoscaler: needs a paid AKS cluster

See `CHANGES.md` for what was corrected compared with the first version of these files.
