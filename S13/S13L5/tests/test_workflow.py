"""Workflow policy checks: pinned actions, least privilege, OIDC instead of keys, staged production deploys."""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).parent.parent
TEXT = (ROOT / ".github" / "workflows" / "ci-cd.yml").read_text()
WF = yaml.safe_load(TEXT)
JOBS = WF["jobs"]


def test_every_action_is_pinned_to_a_full_commit_sha():
    uses = re.findall(r"uses:\s*(\S+)", TEXT)
    assert uses and all(re.fullmatch(r"[\w.-]+/[\w.-]+@[0-9a-f]{40}", u) for u in uses), uses


def test_default_permissions_are_read_only_and_oidc_only_where_needed():
    assert WF["permissions"] == {"contents": "read"}
    with_oidc = {n for n, j in JOBS.items() if j.get("permissions", {}).get("id-token") == "write"}
    assert with_oidc == {"build", "deploy-staging", "deploy-production"}


def test_no_long_lived_cloud_keys():
    assert "AWS_SECRET_ACCESS_KEY" not in TEXT and "aws-access-key-id" not in TEXT


def test_production_waits_for_staging_and_an_environment_gate():
    prod = JOBS["deploy-production"]
    assert "deploy-staging" in prod["needs"] and prod["environment"]["name"] == "production"
    assert JOBS["build"]["if"].startswith("github.event_name == 'push'")


def test_tests_and_scans_gate_the_build():
    assert JOBS["scan"]["needs"] == "test" and set(JOBS["build"]["needs"]) == {"test", "scan"}
