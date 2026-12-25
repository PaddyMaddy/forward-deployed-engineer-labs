"""Wire the slice to the lab stand-ins (mock IdP, PolicyAdmin and CoreClaims) in one process: no ports, no network."""
from fastapi.testclient import TestClient

from app.auth import TokenVerifier, use_verifier
from app.coreclaims import CoreClaimsClient
from app.main import create_app
from app.pipeline import Pipeline
from app.policy_client import PolicyClient
from app.store import Store
from app.telemetry import Telemetry
from lab import mock_coreclaims, mock_policyadmin
from lab.mock_idp import AUDIENCE, ISSUER, MockIdP


def build(mode="auto", extractor=None, sink=None):
    idp = MockIdP()
    use_verifier(TokenVerifier(idp.jwks(), ISSUER, AUDIENCE))
    mock_coreclaims.reset()
    telemetry = Telemetry(sink=sink)
    pipeline = Pipeline(Store(), PolicyClient(TestClient(mock_policyadmin.app, base_url="http://policyadmin.test"), sleep=lambda s: None),
                        CoreClaimsClient(TestClient(mock_coreclaims.app, base_url="http://coreclaims.test"), sleep=lambda s: None),
                        telemetry, extractor=extractor, mode=mode)
    api = TestClient(create_app(pipeline))
    return api, idp, pipeline, telemetry
