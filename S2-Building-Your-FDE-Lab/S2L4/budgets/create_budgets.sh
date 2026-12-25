#!/usr/bin/env bash
# Lab budgets on all three clouds. Run each block after signing in to that cloud's CLI.
# Budgets ALERT; they do not stop spending by themselves. Delete lab resources when you finish a lesson.
set -euo pipefail
EMAIL="paddy@paddymaddy.com"        # <- your own email

# --- AWS (needs: aws configure / aws sso login)
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
aws budgets create-budget --account-id "$ACCOUNT_ID" \
  --budget file://aws-budget.json \
  --notifications-with-subscribers file://aws-notifications.json

# --- Azure (needs: az login). Subscription-scope budget with an 80% alert.
START=$(date -u +%Y-%m-01)
az consumption budget create --budget-name paddymaddy-lab-monthly \
  --amount 20 --category cost --time-grain monthly \
  --start-date "$START" --end-date 2027-12-31
# Add the email alert in the portal: Cost Management > Budgets > paddymaddy-lab-monthly > Alert conditions.

# --- Google Cloud (needs: gcloud auth login). Find your billing account id first.
BILLING=$(gcloud billing accounts list --format="value(name)" --limit=1)
gcloud billing budgets create --billing-account="$BILLING" \
  --display-name="paddymaddy-lab-monthly" --budget-amount=20USD \
  --threshold-rule=percent=0.5 --threshold-rule=percent=0.9 --threshold-rule=percent=1.0
