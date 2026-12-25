"""Checks on the Terraform files that need no Terraform binary: layout, pinning, remote state with locking,
validations, tags and the subnet plan (recomputed in Python with ipaddress, as cidrsubnet() does)."""
import ipaddress
import re
from fnmatch import fnmatch
from pathlib import Path

TF = Path(__file__).parent.parent / "terraform"


IGNORED = [line.rstrip("/") for line in (TF / ".gitignore").read_text().splitlines() if line.strip()]


def committed(path):
    """True for files Git would keep: nothing that terraform/.gitignore excludes (providers, state, plans)."""
    return not any(fnmatch(part, pattern) for part in path.relative_to(TF).parts for pattern in IGNORED)


def read(*parts):
    return (TF.joinpath(*parts)).read_text()


def test_every_root_and_module_pins_terraform_and_the_aws_provider():
    for f in ["modules/network/versions.tf", "modules/storage/versions.tf", "envs/dev/main.tf", "envs/prod/main.tf", "bootstrap/main.tf"]:
        text = read(f)
        assert 'required_version = ">= 1.14.0"' in text and 'version = "~> 6.74"' in text, f


def test_each_environment_has_its_own_state_key_with_native_locking():
    keys = set()
    for env in ("dev", "prod"):
        b = read("envs", env, "backend.tf")
        assert "use_lockfile = true" in b and "encrypt      = true" in b and "dynamodb_table" not in b
        keys.add(re.search(r'key\s*=\s*"([^"]+)"', b).group(1))
    assert keys == {"assistant/dev/terraform.tfstate", "assistant/prod/terraform.tfstate"}


def test_inputs_are_validated_and_defaults_tagged():
    v = read("modules/network/variables.tf")
    assert v.count("validation {") == 3
    assert "default_tags" in read("envs/prod/main.tf")


def test_no_credentials_or_state_in_the_repo():
    for p in TF.rglob("*"):
        if p.is_file() and committed(p):
            text = p.read_text()
            assert "access_key" not in text and "secret_key" not in text, p
    assert {"*.tfstate", "*.tfstate.*", ".terraform"} <= set(IGNORED)


def cidrsubnet(prefix, newbits, netnum):
    net = ipaddress.ip_network(prefix)
    return str(list(net.subnets(prefixlen_diff=newbits))[netnum])


def test_subnet_plan_matches_the_module_formula():
    tiers, azs = ["public", "app", "data"], 2
    plan = {f"{t}-{a}": cidrsubnet("10.20.0.0/16", 4, i * azs + a) for i, t in enumerate(tiers) for a in range(azs)}
    assert plan == {"public-0": "10.20.0.0/20", "public-1": "10.20.16.0/20", "app-0": "10.20.32.0/20",
                    "app-1": "10.20.48.0/20", "data-0": "10.20.64.0/20", "data-1": "10.20.80.0/20"}
    assert "cidrsubnet(var.cidr, 4, pair[0] * length(var.azs) + pair[1])" in read("modules/network/main.tf")


def test_prod_differs_from_dev_only_in_values():
    dev, prod = read("envs/dev/main.tf"), read("envs/prod/main.tf")
    assert dev == prod                                    # same code; the differences live in terraform.tfvars
    assert 'single_nat          = false' in read("envs/prod/terraform.tfvars")
