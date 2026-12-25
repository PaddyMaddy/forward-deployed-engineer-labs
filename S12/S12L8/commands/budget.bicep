// Monthly cost budget for the prod resource group, with the same two alerts as budgets.py.
// az deployment sub create --location eastus --template-file commands/budget.bicep
targetScope = 'subscription'

param amount int = 1200
param resourceGroupName string = 'rg-paddymaddy-prod'
param contactEmails array = [
  'paddy@paddymaddy.com'
]

resource budget 'Microsoft.Consumption/budgets@2023-11-01' = {
  name: 'paddymaddy-prod-monthly'
  properties: {
    category: 'Cost'
    amount: amount
    timeGrain: 'Monthly'
    timePeriod: {
      startDate: '2026-12-01'
      endDate: '2027-11-30'
    }
    filter: {
      dimensions: {
        name: 'ResourceGroupName'
        operator: 'In'
        values: [
          resourceGroupName
        ]
      }
    }
    notifications: {
      forecastOver80Percent: {
        enabled: true
        thresholdType: 'Forecasted'
        operator: 'GreaterThan'
        threshold: 80
        contactEmails: contactEmails
      }
      actualOver100Percent: {
        enabled: true
        thresholdType: 'Actual'
        operator: 'GreaterThan'
        threshold: 100
        contactEmails: contactEmails
      }
    }
  }
}
