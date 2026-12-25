"""One AWS Budget per environment, filtered by the Environment cost allocation tag, with two alerts:
forecast above 80% and actual above 100%. The tag must be ACTIVATED as a cost allocation tag in Billing first.

python budgets.py --account 123456789012
"""
from __future__ import annotations

import argparse

import boto3

import aws_env  # noqa: F401

LIMITS = {"dev": 50, "test": 150, "prod": 1200}
EMAIL = "paddy@paddymaddy.com"


def create_budgets(account: str) -> list[str]:
    b = boto3.client("budgets", region_name="us-east-1")
    made = []
    for env, usd in LIMITS.items():
        name = f"paddymaddy-{env}-monthly"
        b.create_budget(AccountId=account, Budget={
            "BudgetName": name, "BudgetType": "COST", "TimeUnit": "MONTHLY", "BudgetLimit": {"Amount": str(usd), "Unit": "USD"},
            "CostFilters": {"TagKeyValue": [f"user:Environment${env}"]}},
            NotificationsWithSubscribers=[
                {"Notification": {"NotificationType": "FORECASTED", "ComparisonOperator": "GREATER_THAN", "Threshold": 80, "ThresholdType": "PERCENTAGE"},
                 "Subscribers": [{"SubscriptionType": "EMAIL", "Address": EMAIL}]},
                {"Notification": {"NotificationType": "ACTUAL", "ComparisonOperator": "GREATER_THAN", "Threshold": 100, "ThresholdType": "PERCENTAGE"},
                 "Subscribers": [{"SubscriptionType": "EMAIL", "Address": EMAIL}]}])
        made.append(name)
    return made


def show(account: str) -> list[str]:
    b = boto3.client("budgets", region_name="us-east-1")
    out = []
    for bud in b.describe_budgets(AccountId=account)["Budgets"]:
        notes = b.describe_notifications_for_budget(AccountId=account, BudgetName=bud["BudgetName"])["Notifications"]
        alerts = ", ".join(f"{n['NotificationType'].lower()} > {n['Threshold']:.0f}%" for n in notes)
        out.append(f"{bud['BudgetName']:<28} {bud['BudgetLimit']['Amount']:>7} {bud['BudgetLimit']['Unit']}  alerts: {alerts}")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--account", default="123456789012")
    a = ap.parse_args()
    create_budgets(a.account)
    print("\n".join(show(a.account)))
