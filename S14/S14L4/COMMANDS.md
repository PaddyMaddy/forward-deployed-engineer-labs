# Health Probes, Resource Limits and Autoscaling: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Tests, checks and the HPA model

```bash
pip install -r requirements.txt
cd tests; pytest -q; cd ..
python check_manifests.py k8s --require-probes --require-resources
python hpa_math.py
```

## 2. Cluster, image, metrics-server (kind)

```bash
kind create cluster --config kind-config.yaml
docker build -t paddymaddy/triage-api:1.0.0 app
kind load docker-image paddymaddy/triage-api:1.0.0 --name paddymaddy
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
kubectl -n kube-system patch deployment metrics-server --type=json -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'
kubectl top nodes
```

## 3. Probes and limits

```bash
kubectl apply -f k8s/00-namespace.yaml
kubectl -n paddymaddy-ai create secret generic triage-secrets --from-literal=API_TOKEN=$(python -c "import secrets; print(secrets.token_urlsafe(24))")
kubectl apply -f k8s/
kubectl -n paddymaddy-ai get pods -w
kubectl -n paddymaddy-ai patch deploy triage-api --type=json -p '[{"op":"replace","path":"/spec/template/spec/containers/0/livenessProbe/httpGet/path","value":"/nope"}]'
$p = kubectl -n paddymaddy-ai get pods -o name | Select-Object -First 1; kubectl -n paddymaddy-ai describe $p
kubectl -n paddymaddy-ai rollout undo deploy/triage-api
kubectl apply -f k8s/examples/oom-demo.yaml
kubectl -n paddymaddy-ai describe pod oom-demo
kubectl -n paddymaddy-ai delete pod oom-demo
```

## 4. Autoscaling under load

```bash
kubectl -n paddymaddy-ai port-forward svc/triage-api 8080:80
python load.py --url "http://localhost:8080/work?ms=50" --concurrency 20 --seconds 300
kubectl -n paddymaddy-ai get hpa triage-api -w
kubectl -n paddymaddy-ai describe hpa triage-api
```

## 5. Managed clusters (optional, needs a cloud account)

```bash
az aks update -g paddymaddy-rg -n paddymaddy-aks --enable-cluster-autoscaler --min-count 1 --max-count 5
eksctl create cluster --name paddymaddy --region us-east-1 --enable-auto-mode
```

## 6. Clean up

```bash
kind delete cluster --name paddymaddy
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `kubectl -n kube-system patch deployment metrics-server --type=json -p '[{"op":"add",...}]'  (and the liveness patch with -p '[{"op":"replace",...}]')`: `kubectl ... -p '[{\"op\":\"add\",\"path\":\"/spec/template/spec/containers/0/args/-\",\"value\":\"--kubelet-insecure-tls\"}]'  and the same with backslash-escaped double quotes for the liveness patch`. Windows PowerShell 5.1 strips the inner double quotes from a single-quoted JSON argument passed to a native program, so kubectl rejects it; escape each inner quote with a backslash.
- Instead of `kubectl -n paddymaddy-ai describe pod oom-demo (Last State: OOMKilled, exit code 137)`: same command, then scroll up in the terminal. The Last State block sits above Conditions and Events, so the terminal shows only the Events; scroll up to see Terminated, OOMKilled, exit code 137.
