# Changes to these exercise files

- `COMMANDS.md`: corrected; the corrected file is in this folder.
- `infra/terraform/main.tf`: `resource "azurerm_kubernetes_cluster" "aks" { ... network_profile { ... } }` is now `node_provisioning_profile { mode = "Manual" } added after network_profile; line 23 formatted by terraform fmt`.
