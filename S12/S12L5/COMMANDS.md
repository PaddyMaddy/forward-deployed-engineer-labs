# EC2, S3, RDS, IAM, Secrets Manager and SQS for an AI Service: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.
The video runs them in Windows PowerShell (VS Code terminal); the bash form for macOS / Linux follows each block.

## 1. Setup

Windows PowerShell:
```powershell
uv venv
.venv\Scripts\activate
uv pip install -r requirements.txt
# the aws commands in step 3 need an AWS CLI: AWS CLI v2 from aws.amazon.com/cli, or (no installer, no admin) the PyPI one in this venv:
uv pip install awscli
```

macOS / Linux:
```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

## 2. Terminal 1: local AWS

Windows PowerShell:
```powershell
$env:MOTO_IAM_LOAD_MANAGED_POLICIES="true"
moto_server -p 5000
```

macOS / Linux:
```bash
MOTO_IAM_LOAD_MANAGED_POLICIES=true moto_server -p 5000
```

## 3. Terminal 2

Windows PowerShell (activate the venv in this terminal too: `.venv\Scripts\activate`):
```powershell
$env:AWS_ENDPOINT_URL="http://127.0.0.1:5000"
# dummy values so the aws CLI talks to moto (the Python scripts set the same themselves in aws_env.py)
$env:AWS_DEFAULT_REGION="us-east-1"
$env:AWS_ACCESS_KEY_ID="testing"
$env:AWS_SECRET_ACCESS_KEY="testing"
python services.py --env dev
python policy_lint.py paddymaddy-dev-summary-worker
python submit.py --env dev data/vpn-incident-review.md
python worker.py --env dev --once
aws s3 cp s3://paddymaddy-dev-summaries/summaries/vpn-incident-review.json -
aws rds describe-db-instances --endpoint-url http://127.0.0.1:5000 --query "DBInstances[].[DBInstanceIdentifier,Engine,EngineVersion,DBInstanceClass,PubliclyAccessible,StorageEncrypted]" --output table
pytest -q
```

macOS / Linux:
```bash
export AWS_ENDPOINT_URL=http://127.0.0.1:5000
export AWS_DEFAULT_REGION=us-east-1 AWS_ACCESS_KEY_ID=testing AWS_SECRET_ACCESS_KEY=testing   # dummy values so the aws CLI talks to moto
python services.py --env dev
python policy_lint.py paddymaddy-dev-summary-worker
python submit.py --env dev data/vpn-incident-review.md
python worker.py --env dev --once
aws s3 cp s3://paddymaddy-dev-summaries/summaries/vpn-incident-review.json -
aws rds describe-db-instances --endpoint-url http://127.0.0.1:5000 --query "DBInstances[].[DBInstanceIdentifier,Engine,EngineVersion,DBInstanceClass,PubliclyAccessible,StorageEncrypted]" --output table
pytest -q
```

--endpoint-url on the rds line: AWS CLI v2 also takes it from AWS_ENDPOINT_URL, but the PyPI awscli (v1) sends rds calls in us-east-1 to the real rds.amazonaws.com unless the flag is given; with the flag the line works with both.

To run it again from the start, stop moto (Ctrl+C in terminal 1) and start it again: moto keeps everything in memory, and a second python services.py --env dev against the same moto stops with DuplicateTargetGroupName (the network's target group already exists).
