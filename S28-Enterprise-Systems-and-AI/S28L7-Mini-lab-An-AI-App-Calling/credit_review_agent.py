"""Credit-block review: an AI app that works across SAP, a legacy SOAP system, Salesforce and ServiceNow.

For every SAP sales order blocked by the credit check it
  1. reads the order and the business partner from SAP (OData),
  2. reads the credit profile and open invoices from the legacy AR system (SOAP) and maps them,
  3. finds the Salesforce account and its open cases,
  4. applies the credit POLICY (plain code: decisions about money are not left to a language model),
  5. lets the language step write the explanation (template offline; any OpenAI-compatible model if configured),
  6. plans the follow-up: a ServiceNow incident for Credit Control and a Salesforce case for the account owner.
Nothing is written unless --apply is given; writes are idempotent (correlation id SO-<order>) and every step is
appended to an audit trail (out/audit-<date>.jsonl).

    python credit_review_agent.py            # dry run: prints the plan
    python credit_review_agent.py --apply    # creates the records (local mocks unless .env points elsewhere)
"""
from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

from clients.salesforce_client import SalesforceClient
from clients.sap_client import SapODataClient
from clients.servicenow_client import ServiceNowClient
from mapping.legacy_mapper import Customer, map_customer
from settings import Settings

HERE = Path(__file__).parent
TODAY = date(2026, 11, 30)          # fixed for the recorded run; use date.today() in production


@dataclass
class Decision:
    order: str
    action: str                      # recommend-release | hold | escalate-limit
    reasons: list[str]
    projected_pct: int


@dataclass
class Systems:
    sap: SapODataClient
    sf: SalesforceClient
    sn: ServiceNowClient
    legacy: object                   # zeep client (or a stub in tests)
    audit: list[dict] = field(default_factory=list)

    def log(self, step: str, **data) -> None:
        self.audit.append({"ts": datetime.now().isoformat(timespec="seconds"), "step": step, **data})


def policy(order: dict, cust: Customer) -> Decision:
    """Credit policy v3 (sample): the rules a credit controller signed off. Pure code, unit-tested."""
    amount = Decimal(order["TotalNetAmount"])
    projected = cust.balance + amount
    pct = int(projected / cust.credit_limit * 100) if cust.credit_limit else 999
    reasons, worst = [], max((i.days_overdue for i in cust.open_invoices), default=0)
    if cust.status == "closed":
        return Decision(order["SalesOrder"], "hold", ["customer account is closed in the legacy AR system"], pct)
    if any(i.state == "disputed" and i.days_overdue > 60 for i in cust.open_invoices):
        reasons.append(f"disputed invoice overdue {worst} days")
    if cust.status == "on credit hold":
        reasons.append("legacy AR status is 'on credit hold'")
    if reasons:
        return Decision(order["SalesOrder"], "hold", reasons + [f"projected exposure {pct}% of limit"], pct)
    if pct > 100:
        return Decision(order["SalesOrder"], "escalate-limit", [f"projected exposure {pct}% of limit"], pct)
    return Decision(order["SalesOrder"], "recommend-release",
                    [f"projected exposure {pct}% of limit", f"oldest overdue invoice {worst} days (policy max 60)"], pct)


def explain(decision: Decision, order: dict, cust: Customer, account_owner: str) -> str:
    """The language step. Offline it fills a template; with LLM_BASE_URL/LLM_MODEL set it asks a model to rewrite
    the same facts for the account owner (the facts and the decision stay fixed)."""
    facts = (f"Order {order['SalesOrder']} for {cust.name} ({order['TotalNetAmount']} {order['TransactionCurrency']}) "
             f"is blocked by the SAP credit check. Decision: {decision.action}. Reasons: {'; '.join(decision.reasons)}.")
    if not os.getenv("LLM_BASE_URL"):
        return facts + f" Account owner {account_owner} is informed through a Salesforce case."
    from openai import OpenAI      # optional dependency, only for the LLM variant
    llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ.get("LLM_API_KEY", "not-needed"))
    r = llm.chat.completions.create(model=os.environ["LLM_MODEL"], temperature=0, messages=[
        {"role": "system", "content": "Rewrite the facts as a 3-sentence note for a sales account owner. Do not change any number or the decision."},
        {"role": "user", "content": facts}])
    return r.choices[0].message.content.strip()


def review(sys_: Systems, apply: bool) -> list[dict]:
    plans = []
    for order in sys_.sap.credit_blocked_orders():
        bp = sys_.sap.business_partner(order["SoldToParty"])
        sys_.log("sap.read", order=order["SalesOrder"], bp=bp["BusinessPartner"])
        custno = bp["BusinessPartner"].zfill(10)
        raw = sys_.legacy.service.GetCustomer(CUSTNO=custno)
        items = sys_.legacy.service.GetOpenItems(CUSTNO=custno) or []
        cust = map_customer(_plain(raw), [_plain(i) for i in items], TODAY)
        sys_.log("legacy.read", custno=custno, status=cust.status)
        acc = sys_.sf.query(f"SELECT Id, Name, OwnerName__c FROM Account WHERE AccountNumber = '{bp['BusinessPartner']}'")
        owner = acc[0]["OwnerName__c"] if acc else "unassigned"
        decision = policy(order, cust)
        note = explain(decision, order, cust, owner)
        corr = f"SO-{order['SalesOrder']}"
        plan = {"order": order["SalesOrder"], "customer": cust.name, "decision": decision.action,
                "projected_pct": decision.projected_pct, "note": note,
                "servicenow": {"short_description": f"Credit review: SAP order {order['SalesOrder']} ({cust.name})",
                               "priority": "2" if decision.action != "recommend-release" else "3",
                               "assignment_group": "PaddyMaddy Credit Control", "correlation_id": corr},
                "salesforce": {"Subject": f"Order {order['SalesOrder']} credit decision: {decision.action}",
                               "AccountId": acc[0]["Id"] if acc else None, "Priority": "High", "Origin": "Web",
                               "Description": note}}
        if apply:
            existing = sys_.sn.find_by_correlation(corr)
            if existing:
                plan["result"] = f"skipped: {existing['number']} already exists for {corr}"
            else:
                inc = sys_.sn.create_incident(**plan["servicenow"], work_notes=note)
                case_id = sys_.sf.create("Case", plan["salesforce"])
                plan["result"] = f"created {inc['number']} and Case {case_id}"
            sys_.log("write", order=order["SalesOrder"], result=plan["result"])
        plans.append(plan)
    return plans


def _plain(obj) -> dict:
    from zeep.helpers import serialize_object
    return dict(serialize_object(obj, dict)) if not isinstance(obj, dict) else obj


def connect_all(s: Settings, wsdl: str) -> Systems:
    from zeep import Client
    return Systems(SapODataClient(s.sap_base, s.sap_key), SalesforceClient(s.sf_login, s.sf_client_id, s.sf_client_secret),
                   ServiceNowClient(s.sn_url, s.sn_user, s.sn_password), Client(wsdl))


def main() -> None:
    apply = "--apply" in sys.argv
    systems = connect_all(Settings(), os.getenv("LEGACY_WSDL", "http://127.0.0.1:8085/ar?wsdl"))
    for p in review(systems, apply):
        print(f"{p['order']}  {p['customer']:<28} {p['decision']:<18} {p['projected_pct']:>4}%  {p.get('result', 'DRY RUN: nothing written')}")
        print(f"   note: {p['note']}")
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    path = out / f"audit-{TODAY}.jsonl"
    with path.open("a", encoding="utf-8") as fh:
        for row in systems.audit:
            fh.write(json.dumps(row) + "\n")
    print(f"audit: {len(systems.audit)} lines -> {path.relative_to(HERE)}")


if __name__ == "__main__":
    main()
