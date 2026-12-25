"""Compose file policy checks: networks, volumes, health, secrets. No Docker needed."""
from pathlib import Path

import yaml

C = yaml.safe_load((Path(__file__).parent.parent / "compose.yaml").read_text())
S = C["services"]


def test_no_obsolete_version_key_and_a_project_name():
    assert "version" not in C and C["name"] == "paddymaddy-summary"


def test_only_the_api_publishes_a_port_and_the_backend_is_internal():
    assert [n for n, s in S.items() if "ports" in s] == ["api"]
    assert C["networks"]["backend"]["internal"] is True
    assert set(S["db"]["networks"]) == {"backend"} and set(S["redis"]["networks"]) == {"backend"}


def test_stateful_services_use_named_volumes_and_health_checks():
    assert S["db"]["volumes"][0].startswith("pg-data:") and S["redis"]["volumes"][0].startswith("redis-data:")
    assert set(C["volumes"]) == {"pg-data", "redis-data"}
    assert all("healthcheck" in S[n] for n in ("db", "redis"))
    assert S["api"]["depends_on"]["db"]["condition"] == "service_healthy"


def test_passwords_only_through_secrets():
    for name, svc in S.items():
        env = svc.get("environment", {})
        assert not any("PASSWORD" in k and not k.endswith("_FILE") for k in env), name
    assert C["secrets"]["db_password"]["file"] == "./secrets/db_password.txt"
