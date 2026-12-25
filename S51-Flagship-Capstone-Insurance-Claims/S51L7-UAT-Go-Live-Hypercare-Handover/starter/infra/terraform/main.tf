terraform {
  required_version = ">= 1.13"
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 5.15" }
  }
  backend "azurerm" {
    resource_group_name  = "rg-tfstate"
    storage_account_name = "paddymaddytfstate"
    container_name       = "tfstate"
    key                  = "claims-prod.tfstate"
    use_azuread_auth     = true
  }
}

provider "azurerm" {
  features {}
}

data "azurerm_client_config" "me" {}

resource "azurerm_resource_group" "claims" {
  name     = "rg-claims-prod"
  location = "eastus" # data residency: US (BR-09)
}

resource "azurerm_container_registry" "acr" {
  name                = "paddymaddyclaims"
  resource_group_name = azurerm_resource_group.claims.name
  location            = azurerm_resource_group.claims.location
  sku                 = "Standard"
}

resource "azurerm_kubernetes_cluster" "aks" {
  name                      = "aks-claims-prod"
  resource_group_name       = azurerm_resource_group.claims.name
  location                  = azurerm_resource_group.claims.location
  dns_prefix                = "claims"
  oidc_issuer_enabled       = true
  workload_identity_enabled = true
  local_account_disabled    = true

  default_node_pool {
    name                 = "system"
    vm_size              = "Standard_D4s_v5"
    auto_scaling_enabled = true
    min_count            = 2
    max_count            = 5
    zones                = ["1", "2", "3"]
  }

  identity {
    type = "SystemAssigned"
  }

  node_provisioning_profile {
    mode = "Manual"
  }

  azure_active_directory_role_based_access_control {
    azure_rbac_enabled = true
    tenant_id          = data.azurerm_client_config.me.tenant_id
  }

  network_profile {
    network_plugin     = "azure"
    network_policy     = "cilium"
    network_data_plane = "cilium"
  }
}

resource "azurerm_role_assignment" "aks_pull" {
  scope                = azurerm_container_registry.acr.id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_kubernetes_cluster.aks.kubelet_identity[0].object_id
}

resource "azurerm_postgresql_flexible_server" "db" {
  name                          = "psql-claims-prod"
  resource_group_name           = azurerm_resource_group.claims.name
  location                      = azurerm_resource_group.claims.location
  version                       = "17"
  sku_name                      = "GP_Standard_D2ds_v5"
  storage_mb                    = 65536
  zone                          = "1"
  public_network_access_enabled = false
  authentication {
    active_directory_auth_enabled = true
    password_auth_enabled         = false
    tenant_id                     = data.azurerm_client_config.me.tenant_id
  }
}

resource "azurerm_postgresql_flexible_server_configuration" "extensions" {
  name      = "azure.extensions"
  server_id = azurerm_postgresql_flexible_server.db.id
  value     = "VECTOR"
}

resource "azurerm_key_vault" "kv" {
  name                       = "kv-claims-prod"
  resource_group_name        = azurerm_resource_group.claims.name
  location                   = azurerm_resource_group.claims.location
  tenant_id                  = data.azurerm_client_config.me.tenant_id
  sku_name                   = "standard"
  rbac_authorization_enabled = true
  purge_protection_enabled   = true
}
