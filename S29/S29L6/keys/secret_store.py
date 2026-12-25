"""Where the app reads secrets from. Locally: environment variables. In the cloud: Azure Key Vault or AWS Secrets
Manager, with a short cache so a rotated secret is picked up without a restart. Cloud SDKs are imported only when used."""
from __future__ import annotations

import os
import time
from typing import Protocol


class SecretStore(Protocol):
    def get(self, name: str) -> str: ...


class EnvSecretStore:
    def get(self, name: str) -> str:
        value = os.getenv(name.upper().replace("-", "_"))
        if value is None:
            raise KeyError(f"secret {name} not set")
        return value


class AzureKeyVaultStore:
    """pip install azure-identity azure-keyvault-secrets; the app's managed identity needs 'Key Vault Secrets User'."""
    def __init__(self, vault_url: str):
        from azure.identity import DefaultAzureCredential
        from azure.keyvault.secrets import SecretClient
        self.client = SecretClient(vault_url=vault_url, credential=DefaultAzureCredential())

    def get(self, name: str) -> str:
        return self.client.get_secret(name).value            # latest enabled version


class AwsSecretsManagerStore:
    """pip install boto3; the role needs secretsmanager:GetSecretValue. Rotation keeps AWSCURRENT and AWSPREVIOUS."""
    def __init__(self, region: str, stage: str = "AWSCURRENT"):
        import boto3
        self.client, self.stage = boto3.client("secretsmanager", region_name=region), stage

    def get(self, name: str) -> str:
        return self.client.get_secret_value(SecretId=name, VersionStage=self.stage)["SecretString"]


class CachedStore:
    def __init__(self, inner: SecretStore, ttl: float = 300, clock=time.monotonic):
        self.inner, self.ttl, self.clock, self.cache = inner, ttl, clock, {}

    def get(self, name: str) -> str:
        hit = self.cache.get(name)
        if hit and self.clock() - hit[1] < self.ttl:
            return hit[0]
        value = self.inner.get(name)
        self.cache[name] = (value, self.clock())
        return value
