# Azure CLI: subscriptions (or management groups) separate environments; resource groups hold one app's resources.
az login
az account set --subscription "PaddyMaddy-Dev"
az group create --name rg-paddymaddy-dev --location eastus \
  --tags Project=paddymaddy-assistant Environment=dev Owner=paddy@paddymaddy.com CostCenter=FDE-001
az storage account create --name stpaddymaddydev01 --resource-group rg-paddymaddy-dev --sku Standard_LRS \
  --allow-blob-public-access false --min-tls-version TLS1_2 --tags Environment=dev
az resource list --tag Environment=dev --query "[].{name:name,type:type}" --output table
