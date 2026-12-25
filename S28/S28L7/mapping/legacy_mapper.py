"""Map legacy records to clean, typed, AI-ready data, and say what was changed.

Legacy habits handled here: padded upper-case names, one-letter status codes, money as text with implied decimals
(and a leading minus), dates as YYYYMMDD, two-letter dispute codes, zero-filled ids.
"""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel

STATUS = {"A": "active", "S": "on credit hold", "C": "closed"}
DISPUTE = {"DS": "disputed", "OP": "open"}


class Invoice(BaseModel):
    invoice: str
    due: date
    amount: Decimal
    state: str
    days_overdue: int


class Customer(BaseModel):
    customer_id: str
    sap_business_partner: str
    name: str
    status: str
    credit_limit: Decimal
    balance: Decimal
    customer_since: date
    open_invoices: list[Invoice] = []

    @property
    def credit_used_pct(self) -> int:
        return int(self.balance / self.credit_limit * 100) if self.credit_limit else 0


def money(text: str, decimals: int = 2) -> Decimal:
    """'000004385000' -> Decimal('43850.00'); '-00000012550' -> Decimal('-125.50')."""
    t = text.strip()
    sign = -1 if t.startswith("-") else 1
    return sign * Decimal(t.lstrip("+-") or "0").scaleb(-decimals)


def ymd(text: str) -> date:
    return datetime.strptime(text.strip(), "%Y%m%d").date()


BRANDS = {"PADDYMADDY": "PaddyMaddy"}      # names whose spelling title-case would break


def clean_name(text: str) -> str:
    words = text.strip().split()
    return " ".join(BRANDS.get(w, w if w.startswith("(") else w.capitalize()) for w in words).replace("(SAMPLE)", "(sample)")


def read(convert, record: dict, field: str):
    """Convert one field; an unexpected value raises an error that names the field."""
    try:
        return convert(record[field])
    except (ValueError, ArithmeticError) as e:
        raise ValueError(f"{field}: unexpected value {record[field]!r}") from e


def map_customer(raw: dict, items: list[dict], today: date) -> Customer:
    invoices = [Invoice(invoice=i["INVNO"], due=read(ymd, i, "DUEDT"), amount=read(money, i, "AMTCTS"),
                        state=DISPUTE.get(i["DSPCD"].strip(), "unknown"),
                        days_overdue=max(0, (today - read(ymd, i, "DUEDT")).days)) for i in items]
    return Customer(customer_id=raw["CUSTNO"].lstrip("0"), sap_business_partner=raw["SAPBP"].strip(),
                    name=clean_name(raw["CUSTNM"]), status=STATUS.get(raw["STATCD"].strip(), "unknown"),
                    credit_limit=read(money, raw, "CRLMT"), balance=read(money, raw, "CURBAL"),
                    customer_since=read(ymd, raw, "OPENDT"), open_invoices=invoices)


def to_ai_context(c: Customer, source: str) -> str:
    """Short factual text an LLM can use, with every number traceable to the source system."""
    overdue = [i for i in c.open_invoices if i.days_overdue > 0]
    lines = [f"Customer {c.name} (legacy id {c.customer_id}, SAP BP {c.sap_business_partner}) is {c.status}.",
             f"Balance {c.balance:,.2f} of credit limit {c.credit_limit:,.2f} ({c.credit_used_pct}% used).",
             f"{len(c.open_invoices)} open invoices, {len(overdue)} overdue"
             + (f" (oldest {max(i.days_overdue for i in overdue)} days)." if overdue else ".")]
    lines += [f"- {i.invoice} due {i.due} amount {i.amount:,.2f} {i.state}" for i in c.open_invoices]
    lines.append(f"Source: {source}")
    return "\n".join(lines)
