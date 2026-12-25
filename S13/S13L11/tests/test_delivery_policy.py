"""Policy checks across the whole delivery setup."""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).parent.parent
WF_TEXT = (ROOT / ".github" / "workflows" / "pipeline.yml").read_text()
WF = yaml.safe_load(WF_TEXT)
TF = (ROOT / "infra" / "terraform" / "main.tf").read_text()
DOCKERFILE = (ROOT / "Dockerfile").read_text()
COMPOSE = yaml.safe_load((ROOT / "compose.yaml").read_text())


def test_actions_pinned_and_permissions_minimal():
    uses = re.findall(r"uses:\s*(\S+)", WF_TEXT)
    assert all(re.fullmatch(r"[\w.-]+/[\w.-]+@[0-9a-f]{40}", u) for u in uses)
    assert WF["permissions"] == {"contents": "read"}
    assert WF["jobs"]["build"]["permissions"] == {"contents": "read", "packages": "write", "id-token": "write"}


def test_build_once_promote_the_same_image():
    image = "${{ needs.build.outputs.image }}"
    assert image in str(WF["jobs"]["deploy-staging"]) and image in str(WF["jobs"]["deploy-production"])
    assert "deploy-staging" in WF["jobs"]["deploy-production"]["needs"] and WF["jobs"]["deploy-production"]["environment"]["name"] == "production"


def test_dockerfile_and_compose_are_hardened():
    final = DOCKERFILE.split("AS runtime", 1)[1]
    assert "USER 10001" in final and "HEALTHCHECK" in final and DOCKERFILE.count("FROM ") == 2
    api = COMPOSE["services"]["api"]
    assert api["read_only"] is True and api["cap_drop"] == ["ALL"] and "healthcheck" in api


def test_terraform_oidc_trust_is_limited_to_main_and_state_is_locked():
    assert 'values   = ["repo:${var.github_repo}:ref:refs/heads/main"]' in TF
    assert "use_lockfile = true" in TF and 'image_tag_mutability = "IMMUTABLE"' in TF
    assert "access_key" not in TF and "secret_key" not in TF


def test_no_deploy_hook_or_token_in_files():
    hook = "api.render.com/deploy/" + "srv-"                  # built at run time so this file does not match itself
    for p in ROOT.rglob("*"):
        if p.is_file() and p.suffix in {".yml", ".yaml", ".tf", ".sh", ".py", ".toml", ".md"}:
            assert hook not in p.read_text(encoding="utf-8"), p
