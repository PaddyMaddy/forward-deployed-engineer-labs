# Deploy the AI Service to Kubernetes with Autoscaling: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Train, test and run locally

```bash
pip install -r requirements.txt
cd service; python app/train.py data/tickets.csv model; cd ..
cd tests; pytest -q; cd ..
cd service; $env:MODEL_DIR='model'; $env:WARMUP_SECONDS='3'; uvicorn --app-dir app main:app --port 8000
python tools/smoke_test.py http://127.0.0.1:8000
```

## 2. Check the overlays offline

```bash
python tools/check_deploy.py deploy/overlays/kind --require-probes --require-resources
python tools/check_deploy.py deploy/overlays/aks --require-probes --require-resources
kubectl kustomize deploy/overlays/aks | Select-Object -First 40
kubectl kustomize deploy/overlays/aks | Select-String 'image:|replicas:|cpu:'
```

## 3. Deploy to kind

```bash
kind create cluster --name paddymaddy
docker build --progress=plain -t paddymaddy/ai-triage:1.0.0 service
kind load docker-image paddymaddy/ai-triage:1.0.0 --name paddymaddy
helm install eg oci://docker.io/envoyproxy/gateway-helm --version v1.10.0 -n envoy-gateway-system --create-namespace
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
kubectl -n kube-system patch deployment metrics-server --type=json -p '[{\"op\":\"add\",\"path\":\"/spec/template/spec/containers/0/args/-\",\"value\":\"--kubelet-insecure-tls\"}]'
# Use this instead: add before the second command: install MetalLB v0.15.2 (kubectl apply -f https://raw.githubusercontent.com/metallb/metallb/v0.15.2/config/manifests/metallb-native.yaml) and an IPAddressPool plus L2Advertisement from the kind docker network's IPv4 range (On kind there is no load balancer, so the Gateway stays PROGRAMMED False and has no address; MetalLB gives it one)
# (bash form, not for Windows PowerShell) kubectl apply -f deploy/cluster/gatewayclass.yaml
kubectl apply -k deploy/overlays/kind
kubectl -n paddymaddy-ai get pods   # CreateContainerConfigError until the Secret exists
# Use this instead: $env:API_TOKEN = python -c "import secrets; print(secrets.token_urlsafe(24))"   then   --from-literal=API_TOKEN=$env:API_TOKEN
# (bash form, not for Windows PowerShell) export API_TOKEN=$(python -c "import secrets; print(secrets.token_urlsafe(24))")
kubectl -n paddymaddy-ai create secret generic triage-secrets --from-literal=API_TOKEN=$API_TOKEN
kubectl -n paddymaddy-ai get pods,hpa,gateway
```

## 4. Smoke and load test through the gateway

```bash
$env:ENVOY_SERVICE = (kubectl get svc -n envoy-gateway-system --selector=gateway.envoyproxy.io/owning-gateway-namespace=paddymaddy-ai,gateway.envoyproxy.io/owning-gateway-name=ai-gateway -o jsonpath='{.items[0].metadata.name}')
kubectl -n envoy-gateway-system port-forward service/$env:ENVOY_SERVICE 8888:80
$env:API_TOKEN = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String((kubectl -n paddymaddy-ai get secret triage-secrets -o jsonpath='{.data.API_TOKEN}')))   # only in a new terminal
python tools/smoke_test.py http://localhost:8888 --host triage.paddymaddy.local --token-env API_TOKEN
python tools/load.py --url "http://localhost:8888/work?ms=50" --host triage.paddymaddy.local --concurrency 20 --seconds 240
kubectl -n paddymaddy-ai get hpa -w
```

## 5. AKS (optional, paid)

```bash
az group create -n paddymaddy-rg -l eastus
az acr create -g paddymaddy-rg -n paddymaddyacr --sku Basic
az acr build -r paddymaddyacr -t ai-triage:1.0.0 service
az aks create -g paddymaddy-rg -n paddymaddy-aks --node-count 2 --attach-acr paddymaddyacr --enable-cluster-autoscaler --min-count 1 --max-count 5 --generate-ssh-keys
az aks get-credentials -g paddymaddy-rg -n paddymaddy-aks
helm install eg oci://docker.io/envoyproxy/gateway-helm --version v1.10.0 -n envoy-gateway-system --create-namespace
kubectl apply -f deploy/cluster/gatewayclass.yaml
kubectl create namespace paddymaddy-ai
export API_TOKEN=$(python -c "import secrets; print(secrets.token_urlsafe(24))")
kubectl apply -k deploy/overlays/aks
kubectl -n paddymaddy-ai create secret generic triage-secrets --from-literal=API_TOKEN=$API_TOKEN
kubectl -n paddymaddy-ai get gateway ai-gateway   # ADDRESS is the public address
python tools/smoke_test.py http://<gateway address> --host triage.paddymaddy.local --token-env API_TOKEN
```

## 6. Clean up

```bash
kind delete cluster --name paddymaddy
az group delete -n paddymaddy-rg --yes --no-wait
```
