// Catalogue app on Azure App Service for Containers (Linux) + Azure SQL Database, managed identities, no passwords.
// Deploy: az deployment group create -g rg-eshop-prod -f infra/main.bicep -p infra/main.parameters.json -p imageTag=<sha>
targetScope = 'resourceGroup'

param location string = resourceGroup().location
param name string = 'eshop-catalog'
param acrName string
param imageTag string
@description('Entra ID group (object id) that administers the SQL server')
param sqlAdminGroupObjectId string
param sqlAdminGroupName string = 'sg-eshop-sql-admins'

resource logs 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: 'log-${name}'
  location: location
  properties: { sku: { name: 'PerGB2018' }, retentionInDays: 30 }
}

resource appInsights 'Microsoft.Insights/components@2020-02-02' = {
  name: 'appi-${name}'
  location: location
  kind: 'web'
  properties: { Application_Type: 'web', WorkspaceResourceId: logs.id }
}

resource acr 'Microsoft.ContainerRegistry/registries@2023-07-01' existing = {
  name: acrName
}

resource plan 'Microsoft.Web/serverfarms@2024-04-01' = {
  name: 'asp-${name}'
  location: location
  kind: 'linux'
  sku: { name: 'P0v3', capacity: 2 }
  properties: { reserved: true }
}

resource sql 'Microsoft.Sql/servers@2023-08-01' = {
  name: 'sql-${name}-${uniqueString(resourceGroup().id)}'
  location: location
  properties: {
    minimalTlsVersion: '1.2'
    administrators: {
      administratorType: 'ActiveDirectory'
      azureADOnlyAuthentication: true
      login: sqlAdminGroupName
      sid: sqlAdminGroupObjectId
      tenantId: subscription().tenantId
      principalType: 'Group'
    }
  }
}

resource db 'Microsoft.Sql/servers/databases@2023-08-01' = {
  parent: sql
  name: 'CatalogDb'
  location: location
  sku: { name: 'GP_S_Gen5_2', tier: 'GeneralPurpose' }
  properties: { autoPauseDelay: 60, minCapacity: json('0.5') }
}

resource web 'Microsoft.Web/sites@2024-04-01' = {
  name: 'app-${name}-${uniqueString(resourceGroup().id)}'
  location: location
  identity: { type: 'SystemAssigned' }
  properties: {
    serverFarmId: plan.id
    httpsOnly: true
    siteConfig: {
      linuxFxVersion: 'DOCKER|${acr.properties.loginServer}/eshop-catalog:${imageTag}'
      acrUseManagedIdentityCreds: true
      healthCheckPath: '/healthz'
      minTlsVersion: '1.2'
      ftpsState: 'Disabled'
      appSettings: [
        { name: 'WEBSITES_PORT', value: '8080' }
        { name: 'APPLICATIONINSIGHTS_CONNECTION_STRING', value: appInsights.properties.ConnectionString }
        { name: 'ConnectionStrings__CatalogDb', value: 'Server=tcp:${sql.properties.fullyQualifiedDomainName},1433;Database=CatalogDb;Authentication=Active Directory Default;Encrypt=True' }
      ]
    }
  }
}

// The web app pulls images from ACR with its managed identity (AcrPull)
resource acrPull 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(acr.id, web.id, 'acrpull')
  scope: acr
  properties: {
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '7f951dda-4ed3-4680-a7ca-43fe172d538d')
    principalId: web.identity.principalId
    principalType: 'ServicePrincipal'
  }
}

output url string = 'https://${web.properties.defaultHostName}'
output webPrincipalId string = web.identity.principalId
