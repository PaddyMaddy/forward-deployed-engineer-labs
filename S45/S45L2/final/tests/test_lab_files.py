"""Checks on the lab wiring that need no Docker or JDK: ports, gateway rules, and that the new service's test fixture
is exactly the golden master recorded from the legacy app."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_published_ports_are_local_only():
    ports = re.findall(r'ports: \["([^"]+)"\]', (ROOT / "compose.yaml").read_text())
    assert ports and all(p.startswith("127.0.0.1:99") for p in ports)


def test_gateway_never_routes_internal_endpoints():
    conf = (ROOT / "gateway/nginx.conf").read_text()
    assert "location /internal/ { return 404; }" in conf
    assert "include /etc/nginx/routes/*.conf;" in conf


def test_route_file_has_a_known_target():
    route = (ROOT / "gateway/routes/vets.conf").read_text()
    default = re.search(r"default\s+(\S+);", route).group(1)
    assert default in ("monolith", "comparator", "vets_service", "$vets_split")


def test_vets_service_fixture_is_the_golden_master():
    golden = json.loads((ROOT / "golden/legacy-java8.json").read_text())["vets-json"]["json"]
    fixture = json.loads((ROOT / "vets-service/src/test/resources/legacy-vets.json").read_text())
    assert fixture == golden


def test_subset_cases_exist_in_golden():
    golden = json.loads((ROOT / "golden/legacy-java8.json").read_text())
    assert all(c["id"] in golden for c in json.loads((ROOT / "cases-vets.json").read_text()))
