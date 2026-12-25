# Azure: the budget is declared in commands/budget.bicep (run from the top folder of the exercise files), then a daily cost export
az deployment sub create --name paddymaddy-prod-budget --location eastus --template-file commands/budget.bicep
az costmanagement export create --name paddymaddy-daily-actuals --type ActualCost --timeframe MonthToDate \
  --scope "subscriptions/<subscription-id>" --storage-account-id <storage-account-resource-id> \
  --storage-container cost-exports --storage-directory daily --recurrence Daily --recurrence-period from=2026-12-01T00:00:00 to=2027-11-30T00:00:00
# Google Cloud: budget with 80% / 100% alerts on a billing account, filtered by project
gcloud billing budgets create --billing-account=<billing-account-id> --display-name=paddymaddy-prod-monthly \
  --budget-amount=1200USD --filter-projects=projects/paddymaddy-assistant-prod --threshold-rule=percent=0.8,basis=forecasted-spend --threshold-rule=percent=1.0
