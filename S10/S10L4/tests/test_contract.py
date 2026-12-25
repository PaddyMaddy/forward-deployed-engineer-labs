"""Consumer contract tests: check the partner's real answers against what OUR code relies on."""
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker, ValidationError
from referencing import Registry, Resource

from partner_client import PartnerClient

C = Path(__file__).parent.parent / "contracts"
CUSTOMER = json.loads((C / "customer.v2.schema.json").read_text())
PAGE = json.loads((C / "customer-page.v2.schema.json").read_text())
REG = Registry().with_resource("https://paddymaddy.com/contracts/partner/customer.v2.json", Resource.from_contents(CUSTOMER))
VALIDATOR = Draft202012Validator(PAGE, registry=REG, format_checker=FormatChecker())


def test_every_page_matches_the_contract(server, store):
    c = PartnerClient(server, store, sleep=lambda s: None)
    cursor, pages = None, 0
    while True:
        body = c.get("/v2/customers", limit=10, **({"cursor": cursor} if cursor else {})).json()
        VALIDATOR.validate(body)
        pages += 1
        cursor = body["next_cursor"]
        if not cursor:
            break
    assert pages == 3


def test_new_fields_from_the_provider_do_not_break_us(server, store):
    first = PartnerClient(server, store, sleep=lambda s: None).get("/v2/customers", limit=1).json()["data"][0]
    assert "segment" in first            # not in our contract, and that is fine (tolerant reader)
    VALIDATOR.validate({"data": [first], "next_cursor": None})


def test_a_breaking_change_is_caught_before_production(server, store):
    import partner_api
    partner_api.BREAKING["rename_email"] = True
    body = PartnerClient(server, store, sleep=lambda s: None).get("/v2/customers", limit=2).json()
    with pytest.raises(ValidationError, match="'email' is a required property"):
        VALIDATOR.validate(body)
