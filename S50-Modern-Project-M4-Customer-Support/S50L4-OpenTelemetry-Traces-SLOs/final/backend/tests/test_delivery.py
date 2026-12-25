import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import canary_gate  # noqa: E402


def sample(name):
    return json.loads((ROOT / "data" / "canary" / name).read_text())


def test_canary_decisions():
    assert canary_gate.decide(sample("canary-good.json"))[0] == "PROMOTE"
    d, why = canary_gate.decide(sample("canary-bad.json"))
    assert d == "ROLLBACK" and "hand-off rate" in why[0]
    assert canary_gate.decide(sample("canary-early.json"))[0] == "WAIT"


def test_pipeline_shape():
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "deploy.yml").read_text())
    assert wf["permissions"]["id-token"] == "write" and list(wf["jobs"]) == ["test", "build", "deploy"]
    uses = [s.get("uses", "") for j in wf["jobs"].values() for s in j["steps"]]
    assert "aws-actions/amazon-ecs-deploy-task-definition@v2" in uses and not any("aws-access-key-id" in json.dumps(j) for j in wf["jobs"].values())


def test_terraform_uses_native_canary_with_alarm_rollback():
    ecs = (ROOT / "infra" / "terraform" / "ecs.tf").read_text()
    assert 'strategy             = "CANARY"' in ecs and "rollback    = true" in ecs and "advanced_configuration" in ecs
    assert "manage_master_user_password = true" in (ROOT / "infra" / "terraform" / "data.tf").read_text()
