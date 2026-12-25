# Changes to these exercise files

- `COMMANDS.md`: corrected; the corrected file is in this folder.
- `infra/terraform/main.tf`: `resource "azurerm_kubernetes_cluster" "aks" { ... network_profile { ... } }` is now `node_provisioning_profile { mode = "Manual" } added after network_profile; line 23 formatted by terraform fmt`.
- `Dockerfile`: `COPY claims_api intake mcp_server integrations facade legacy new_service ./` is now `COPY claims_api ./claims_api (and one COPY per package for intake, mcp_server, integrations, facade, legacy, new_service)`.
