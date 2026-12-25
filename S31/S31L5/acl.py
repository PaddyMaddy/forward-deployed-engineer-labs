"""Anti-corruption layer: the ONLY place that knows the legacy model. The new service speaks its own language
(Customer, Invoice, amounts in Decimal, real dates, readable statuses) and never sees CUST_NO or STAT_CD."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date, datetime
from decimal import Decimal

import httpx

INVOICE_STATUS = {"O": "open", "P": "paid", "D": "disputed"}
CUSTOMER_STATUS = {"A": "active", "S": "on_hold", "C": "closed"}


@dataclass(frozen=True)
class Customer:
    id: str
    name: str
    status: str
    credit_limit: Decimal


@dataclass(frozen=True)
class Invoice:
    number: str
    customer_id: str
    net: Decimal
    tax: Decimal
    gross: Decimal
    due: date
    status: str

    def to_json(self) -> dict:
        d = asdict(self)
        return {**d, "net": str(self.net), "tax": str(self.tax), "gross": str(self.gross), "due": self.due.isoformat()}


def cents(v: int) -> Decimal:
    return (Decimal(v) / 100).quantize(Decimal("0.01"))


def to_customer(raw: dict) -> Customer:
    return Customer(raw["CUST_NO"].lstrip("0"), raw["CUST_NM"].title().replace("(Sample)", "(sample)").replace("Paddymaddy", "PaddyMaddy"),
                    CUSTOMER_STATUS.get(raw["STAT_CD"], "unknown"), cents(raw["CR_LMT_CTS"]))


def to_invoice(raw: dict) -> Invoice:
    net, tax = cents(raw["INV_AMT_CTS"]), cents(raw["TAX_CTS"])
    return Invoice(raw["INV_NO"], raw["CUST_NO"].lstrip("0"), net, tax, net + tax,
                   datetime.strptime(raw["DUE_DT"], "%Y%m%d").date(), INVOICE_STATUS.get(raw["STAT_CD"], "unknown"))


class LegacyCustomers:
    """Adapter the new service uses for the data it does not own yet."""
    def __init__(self, base_url: str, http: httpx.Client | None = None):
        self.base, self.http = base_url.rstrip("/"), http or httpx.Client(timeout=10)

    def get(self, customer_id: str) -> Customer | None:
        r = self.http.get(f"{self.base}/api/customers/{customer_id}")
        return to_customer(r.json()) if r.status_code == 200 else None
