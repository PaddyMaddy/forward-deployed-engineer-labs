# Deploy the upgraded image (needs an Azure subscription)

Azure Container Apps, with the Azure CLI (`az`, containerapp extension):

```bash
az login
az group create -n rg-paddymaddy-invoices -l eastus
az containerapp up -n invoice-api -g rg-paddymaddy-invoices \
   --image ghcr.io/<your-org>/<your-repo>/invoice-api:<git-sha> --ingress external --target-port 8080
az containerapp revision set-mode -n invoice-api -g rg-paddymaddy-invoices --mode multiple      # needed before splitting traffic
# canary: deploy the new revision with 0% traffic, then shift
az containerapp ingress traffic set -n invoice-api -g rg-paddymaddy-invoices --revision-weight latest=10 <old-revision>=90
# rollback: all traffic back to the old revision, no rebuild
az containerapp ingress traffic set -n invoice-api -g rg-paddymaddy-invoices --revision-weight latest=0 <old-revision>=100
```

Locally (real in the course): `docker run --rm -p 8081:8080 paddymaddy/invoice-api:2.0.0`
Rollback = shift the traffic weight back to the previous revision (no rebuild).
