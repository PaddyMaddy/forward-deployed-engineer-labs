# Pods, Deployments, Services, Ingress and Secrets on kind: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Tests and offline checks

```bash
pip install -r requirements.txt
cd tests; pytest -q; cd ..
python check_manifests.py k8s
```

## 2. Cluster and image

```bash
kind create cluster --config kind-config.yaml
kubectl get nodes
docker build -t paddymaddy/triage-api:1.0.0 app
kind load docker-image paddymaddy/triage-api:1.0.0 --name paddymaddy
```

## 3. A bare Pod first

```bash
kubectl apply -f k8s/00-namespace.yaml -f k8s/examples/pod.yaml
kubectl -n paddymaddy-ai get pods -o wide
kubectl -n paddymaddy-ai logs triage-pod
kubectl -n paddymaddy-ai delete pod triage-pod
```

## 4. Secret, Deployment, Service

```bash
kubectl -n paddymaddy-ai create secret generic triage-secrets --from-literal=API_TOKEN=$(python -c "import secrets; print(secrets.token_urlsafe(24))")
kubectl apply -f k8s/00-namespace.yaml -f k8s/01-configmap.yaml -f k8s/02-deployment.yaml -f k8s/03-service.yaml
kubectl -n paddymaddy-ai get deploy,rs,pods,svc
kubectl -n paddymaddy-ai delete pod -l app.kubernetes.io/name=triage-api --wait=false
kubectl -n paddymaddy-ai get pods -w
```

## 5. Call the API through the Service

```bash
kubectl -n paddymaddy-ai port-forward svc/triage-api 8080:80
$TOKEN = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String((kubectl -n paddymaddy-ai get secret triage-secrets -o jsonpath='{.data.API_TOKEN}')))
curl -s -X POST localhost:8080/triage -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d '{"text":"VPN keeps dropping in the Austin office"}'
```

## 6. Gateway API with Envoy Gateway

```bash
helm install eg oci://docker.io/envoyproxy/gateway-helm --version v1.10.0 -n envoy-gateway-system --create-namespace
kubectl wait --timeout=5m -n envoy-gateway-system deployment/envoy-gateway --for=condition=Available
kubectl apply -f k8s/04-gateway.yaml -f k8s/05-httproute.yaml
kubectl -n paddymaddy-ai get gateway,httproute
export ENVOY_SERVICE=$(kubectl get svc -n envoy-gateway-system --selector=gateway.envoyproxy.io/owning-gateway-namespace=paddymaddy-ai,gateway.envoyproxy.io/owning-gateway-name=triage-gw -o jsonpath='{.items[0].metadata.name}')
kubectl -n envoy-gateway-system port-forward service/${ENVOY_SERVICE} 8888:80
curl -s -X POST localhost:8888/triage -H 'Host: triage.paddymaddy.local' -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d '{"text":"Locked out after MFA reset"}'
```

## 7. Clean up

```bash
kind delete cluster --name paddymaddy
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `kubectl -n paddymaddy-ai create secret generic triage-secrets --from-literal=API_TOKEN=$(python3 -c ...)`: same command with python instead of python3. Python3 is a Store shortcut on Windows; python runs the same code.
- Instead of `curl -s -X POST localhost:8080/triage -H ... -d '{"text":...}' (also the 8888 call)`: '{"text":"..."}' | curl.exe -s -X POST localhost:8080/triage -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d "@-". Curl is Invoke-WebRequest in PowerShell and quotes in JSON are stripped; curl.exe with the body piped in works.
- Instead of `export ENVOY_SERVICE=$(kubectl get svc -n envoy-gateway-system ... -o jsonpath='{.items[0].metadata.name}')`: `$env:ENVOY_SERVICE = kubectl get svc -n envoy-gateway-system --selector=... -o jsonpath='{.items[0].metadata.name}'`. Export and $( ) are bash; PowerShell sets environment variables with $env:.
