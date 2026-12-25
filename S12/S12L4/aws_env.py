"""Point boto3 at moto (no AWS account). Real AWS: unset AWS_ENDPOINT_URL and use your own profile."""
import os

os.environ.setdefault("AWS_DEFAULT_REGION", "us-east-1")
if os.getenv("USE_REAL_AWS") != "1":
    os.environ.setdefault("AWS_ACCESS_KEY_ID", "testing")       # moto accepts any value; never put real keys in code
    os.environ.setdefault("AWS_SECRET_ACCESS_KEY", "testing")
