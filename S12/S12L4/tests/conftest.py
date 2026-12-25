import os

import pytest
from moto import mock_aws


@pytest.fixture(autouse=True)
def aws():
    os.environ.update(AWS_DEFAULT_REGION="us-east-1", AWS_ACCESS_KEY_ID="testing", AWS_SECRET_ACCESS_KEY="testing",
                      MOTO_IAM_LOAD_MANAGED_POLICIES="true")          # load AWS managed policies such as AmazonSSMManagedInstanceCore
    os.environ.pop("AWS_ENDPOINT_URL", None)
    with mock_aws():
        yield
