"""Load and check one environment's settings. Same code everywhere, different config per environment."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

REQUIRED_TAGS = ("Project", "Environment", "Owner", "CostCenter")


@dataclass(frozen=True)
class Settings:
    environment: str
    account_alias: str
    region: str
    instance_type: str
    min_instances: int
    max_instances: int
    multi_az: bool
    artifact_retention_days: int
    log_retention_days: int
    delete_protection: bool
    budget_usd: int

    def tags(self) -> dict[str, str]:
        return {"Project": "paddymaddy-assistant", "Environment": self.environment, "Owner": "paddy@paddymaddy.com", "CostCenter": "FDE-001"}

    def name(self, resource: str) -> str:
        """Naming convention: <project>-<env>-<resource>, all lowercase (S3 bucket names must be globally unique)."""
        return f"paddymaddy-{self.environment}-{resource}"


def load(env: str, folder: Path = Path(__file__).parent / "config") -> Settings:
    data = yaml.safe_load((folder / f"{env}.yaml").read_text(encoding="utf-8"))
    s = Settings(**data)
    problems = []
    if s.environment != env:
        problems.append(f"file {env}.yaml says environment={s.environment}")
    if s.environment == "prod" and not (s.multi_az and s.delete_protection and s.min_instances >= 2):
        problems.append("prod must be multi-AZ, delete-protected and run at least 2 instances")
    if s.min_instances > s.max_instances:
        problems.append("min_instances is larger than max_instances")
    if problems:
        raise ValueError(f"{env}: " + "; ".join(problems))
    return s
