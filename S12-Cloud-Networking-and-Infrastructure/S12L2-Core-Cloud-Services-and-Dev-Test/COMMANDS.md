# Core Cloud Services and Dev, Test and Prod Environments: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.
Windows PowerShell first; the bash form (macOS / Linux) follows each block.

## 1. Setup

```powershell
uv venv
.venv\Scripts\activate
uv pip install -r requirements.txt
# AWS CLI for the parameter query in step 3: install AWS CLI v2 (https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html),
# or, without admin rights, the Python edition inside this venv:
uv pip install awscli
```

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
uv pip install awscli        # only if AWS CLI v2 is not installed
```

## 2. Terminal 1: local AWS

```powershell
.venv\Scripts\activate
moto_server -p 5000
```

```bash
source .venv/bin/activate
moto_server -p 5000
```

## 3. Terminal 2

```powershell
.venv\Scripts\activate
$env:AWS_ENDPOINT_URL="http://127.0.0.1:5000"
# region and dummy keys, so the aws CLI talks to moto (the Python scripts set these themselves in aws_env.py)
$env:AWS_DEFAULT_REGION="us-east-1"
$env:AWS_ACCESS_KEY_ID="testing"
$env:AWS_SECRET_ACCESS_KEY="testing"
python bootstrap.py --env dev
python bootstrap.py --env prod
python bootstrap.py --inventory
aws ssm get-parameters-by-path --path /paddymaddy/prod --query "Parameters[].[Name,Value]" --output table
pytest -q
```

```bash
source .venv/bin/activate
export AWS_ENDPOINT_URL=http://127.0.0.1:5000
export AWS_DEFAULT_REGION=us-east-1 AWS_ACCESS_KEY_ID=testing AWS_SECRET_ACCESS_KEY=testing
python bootstrap.py --env dev
python bootstrap.py --env prod
python bootstrap.py --inventory
aws ssm get-parameters-by-path --path /paddymaddy/prod --query "Parameters[].[Name,Value]" --output table
pytest -q
```

## 4. Real AWS (creates billable resources)

Use a new terminal, or remove the moto settings first: the dummy keys from step 3 would otherwise win over your profile.

```powershell
Remove-Item Env:AWS_ENDPOINT_URL, Env:AWS_ACCESS_KEY_ID, Env:AWS_SECRET_ACCESS_KEY -ErrorAction SilentlyContinue
$env:USE_REAL_AWS="1"
$env:AWS_PROFILE="paddymaddy-dev"
python bootstrap.py --env dev
```

```bash
unset AWS_ENDPOINT_URL AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY
USE_REAL_AWS=1 AWS_PROFILE=paddymaddy-dev python bootstrap.py --env dev
```

If the bucket name is taken, add your own suffix in `settings.name()` or use your account regional namespace.
Delete what you created when you are done.
