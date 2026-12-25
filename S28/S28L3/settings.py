"""Connection settings from environment variables (.env), defaulting to the local mocks."""
import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


@dataclass(frozen=True)
class Settings:
    sap_base: str = os.getenv("SAP_BASE_URL", "http://127.0.0.1:8082/s4hanacloud/sap/opu/odata/sap")
    sap_key: str = os.getenv("SAP_API_KEY", "local-mock")
    sf_login: str = os.getenv("SF_LOGIN_URL", "http://127.0.0.1:8083")
    sf_client_id: str = os.getenv("SF_CLIENT_ID", "paddymaddy-local-client")
    sf_client_secret: str = os.getenv("SF_CLIENT_SECRET", "change-me-locally")
    sn_url: str = os.getenv("SN_INSTANCE_URL", "http://127.0.0.1:8081")
    sn_user: str = os.getenv("SN_USER", "paddy.admin")
    sn_password: str = os.getenv("SN_PASSWORD", "change-me-locally")
