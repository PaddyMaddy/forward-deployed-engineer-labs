import json
import re
from pathlib import Path

from tools.db_cutover import fingerprint, rehearse

ROOT = Path(__file__).resolve().parents[1]


def test_cutover_rehearsal_switches_when_everything_matches(tmp_path):
    assert rehearse(tmp_path)["switched"]
    assert json.loads((tmp_path / "active-connection.json").read_text()) == {"CatalogDb": "target"}
    assert not (tmp_path / "MAINTENANCE").exists()


def test_cutover_rolls_back_on_a_missing_row(tmp_path):
    assert not rehearse(tmp_path, break_copy=True)["switched"]
    assert json.loads((tmp_path / "active-connection.json").read_text()) == {"CatalogDb": "source"}


def test_cutover_rolls_back_on_a_changed_price(tmp_path):
    assert not rehearse(tmp_path, break_price=True)["switched"]
    a, b = fingerprint(tmp_path / "source-sqlserver.db")["Catalog"], fingerprint(tmp_path / "target-azuresql.db")["Catalog"]
    assert a["rows"] == b["rows"] and a["per_brand"] == b["per_brand"]      # counts alone would have missed it
    assert a["sum_price"] != b["sum_price"] and a["hash"] != b["hash"]


def test_items_per_brand_are_reconciled(tmp_path):
    rehearse(tmp_path)
    assert fingerprint(tmp_path / "target-azuresql.db")["Catalog"]["per_brand"] == {
        "PaddyMaddy Home": 3, "Harbor Basics (sample)": 2, "Nordic Craft (sample)": 3}


def test_bicep_uses_identities_not_passwords():
    b = (ROOT / "infra/main.bicep").read_text()
    for needed in ["azureADOnlyAuthentication: true", "acrUseManagedIdentityCreds: true", "healthCheckPath: '/healthz'",
                   "Authentication=Active Directory Default", "type: 'SystemAssigned'", "httpsOnly: true"]:
        assert needed in b, needed
    code = "\n".join(l for l in b.splitlines() if not l.strip().startswith("//"))
    assert not re.search(r"(?i)administratorLoginPassword|password\s*:", code)


def test_cd_waits_for_ci_and_an_environment_approval():
    cd = (ROOT / ".github/workflows/cd.yml").read_text()
    assert "workflows: [ci]" in cd and "environment: production" in cd and "/healthz" in cd
