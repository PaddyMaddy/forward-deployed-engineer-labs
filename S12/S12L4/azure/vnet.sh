# The same network on Azure (Azure CLI). VNet = VPC, NSG = security group (Azure NSGs are attached to subnets or NICs),
# Application Gateway (layer 7) or Azure Load Balancer (layer 4) = ALB. Subnets in Azure span all zones of the region.
RG=rg-paddymaddy-dev; LOC=eastus
az group create -n $RG -l $LOC
az network vnet create -g $RG -n vnet-paddymaddy-dev --address-prefixes 10.20.0.0/16 --location $LOC
az network vnet subnet create -g $RG --vnet-name vnet-paddymaddy-dev -n snet-public --address-prefixes 10.20.0.0/20
az network vnet subnet create -g $RG --vnet-name vnet-paddymaddy-dev -n snet-app    --address-prefixes 10.20.32.0/20
az network vnet subnet create -g $RG --vnet-name vnet-paddymaddy-dev -n snet-data   --address-prefixes 10.20.64.0/20
az network vnet subnet create -g $RG --vnet-name vnet-paddymaddy-dev -n snet-appgw  --address-prefixes 10.20.96.0/24
az network nsg create -g $RG -n nsg-app
az network nsg rule create -g $RG --nsg-name nsg-app -n allow-appgw-8000 --priority 100 \
  --source-address-prefixes 10.20.96.0/24 --destination-port-ranges 8000 --access Allow --protocol Tcp
# Azure's default rule AllowVNetInBound lets every subnet of the network in: deny the rest
az network nsg rule create -g $RG --nsg-name nsg-app -n deny-other-subnets --priority 200 \
  --source-address-prefixes VirtualNetwork --destination-port-ranges '*' --access Deny --protocol '*'
az network vnet subnet update -g $RG --vnet-name vnet-paddymaddy-dev -n snet-app --network-security-group nsg-app
az network public-ip create -g $RG -n pip-nat-dev --sku Standard   # the NAT gateway below needs this Standard public IP first
az network nat gateway create -g $RG -n natgw-paddymaddy-dev --public-ip-addresses pip-nat-dev
az network vnet subnet update -g $RG --vnet-name vnet-paddymaddy-dev -n snet-app --nat-gateway natgw-paddymaddy-dev
az network public-ip create -g $RG -n pip-appgw-dev --sku Standard
az network application-gateway create -g $RG -n agw-paddymaddy-dev --sku Standard_v2 --capacity 2 \
  --vnet-name vnet-paddymaddy-dev --subnet snet-appgw --public-ip-address pip-appgw-dev --priority 100 \
  --frontend-port 80 --http-settings-port 8000 --http-settings-protocol Http
