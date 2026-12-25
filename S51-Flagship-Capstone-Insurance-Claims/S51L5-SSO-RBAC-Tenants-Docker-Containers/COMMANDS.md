# Commands: SSO, RBAC, tenants, Docker, Kubernetes, CI/CD and Terraform

Run every command from the project folder (the folder that holds `requirements.txt`).
Windows PowerShell first; the bash form follows where it differs.

## 1. Set up the project (once)

Windows PowerShell:

    uv venv
    .venv\Scripts\activate
    uv pip install -r requirements.txt

bash:

    uv venv && source .venv/bin/activate && uv pip install -r requirements.txt

## 2. Role-based access tests

    pytest -q tests/test_rbac.py

Expected: `5 passed`.

## 3. Terraform checks (no Azure sign-in needed)

    terraform -chdir=infra/terraform fmt -check

Expected: it lists `main.tf` and exits with code 3. See the code in PowerShell with `$LASTEXITCODE` (bash: `echo $?`).

    terraform -chdir=infra/terraform fmt
    terraform -chdir=infra/terraform init -backend=false
    terraform -chdir=infra/terraform validate

With the azurerm provider 5.15, validate fails: the AKS cluster needs a `node_provisioning_profile` block.
Add it inside `resource "azurerm_kubernetes_cluster" "aks"`, after `network_profile`:

    node_provisioning_profile {
      mode = "Manual"
    }

Run `terraform -chdir=infra/terraform validate` again. Expected: `Success! The configuration is valid.`

Plan against your own subscription only after signing in with `az login` and creating the state storage account named in the backend block:

    terraform -chdir=infra/terraform init
    terraform -chdir=infra/terraform plan

## 4. The whole suite

    pytest -q

Expected: `24 passed`.


> **Step:** Open config/entra.json and set "audience" to the client ID of your own API app registration (version 2 tokens carry the client ID as the audience). The tests use the placeholder as it ships, so leave it unchanged until you connect a real tenant. 

## The six fixes (corrected files in this folder)

1. `config/entra.json`: set `audience` to the API registration's client ID (version 2 tokens), not `api://paddymaddy-claims`.
2. `Dockerfile`: one `COPY <package> ./<package>` per package instead of one COPY of seven folders.
3. `infra/terraform/main.tf`: `terraform fmt` (line 23 comment spacing).
4. `infra/terraform/main.tf`: the `node_provisioning_profile` block with `mode = "Manual"`.
5. `.github/workflows/ci-cd.yml`: `astral-sh/setup-uv@v10.4.1` (a full release tag) instead of `@v10`.
6. `.github/workflows/ci-cd.yml`: `use-kubelogin: "true"` in the `azure/aks-set-context` step, and give the deploy identity a Kubernetes role on the cluster.
