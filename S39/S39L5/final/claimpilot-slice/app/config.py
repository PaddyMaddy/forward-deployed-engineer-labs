"""Settings from environment variables; no secrets in code (production: managed identity + Key Vault)."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    issuer: str = os.getenv("CLAIMPILOT_ISSUER", "https://login.microsoftonline.com/00000000-0000-0000-0000-000000000000/v2.0")
    audience: str = os.getenv("CLAIMPILOT_AUDIENCE", "api://claimpilot")
    policyadmin_url: str = os.getenv("POLICYADMIN_URL", "http://policyadmin.test")
    coreclaims_url: str = os.getenv("CORECLAIMS_URL", "http://coreclaims.test")
    intake_mode: str = os.getenv("INTAKE_MODE", "auto")          # "auto" or "manual" (kill switch, FR-16)
