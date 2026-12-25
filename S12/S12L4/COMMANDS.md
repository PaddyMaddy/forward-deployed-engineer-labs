# A VPC with Subnets, Security Groups and a Load Balancer: Commands

Every command shown in the video, in order. Run them from the project folder (the one with network.py).
The video uses Windows PowerShell; the bash form follows each PowerShell block for macOS / Linux.
You need the AWS CLI v2 for step 3 (https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html).

## 1. Setup

```powershell
uv venv
.venv\Scripts\activate
uv pip install -r requirements.txt
```

```bash
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

## 2. Terminal 1: local AWS (leave it running)

```powershell
moto_server -p 5000
```

## 3. Terminal 2

Activate the venv in this terminal too. The scripts set the region and moto's dummy keys themselves (aws_env.py); the AWS CLI needs them as well,
so set them once (dummy values: moto accepts anything; never put real keys here).

```powershell
$env:AWS_DEFAULT_REGION="us-east-1"; $env:AWS_ACCESS_KEY_ID="testing"; $env:AWS_SECRET_ACCESS_KEY="testing"
$env:AWS_ENDPOINT_URL="http://127.0.0.1:5000"
python network.py --env dev
```

Copy the `"vpc"` value from the JSON (it differs on every run) and use it below in place of `vpc-0123456789abcdef0`:

```powershell
aws ec2 describe-subnets --filters Name=vpc-id,Values=vpc-0123456789abcdef0 --query "Subnets[].[Tags[?Key=='Name']|[0].Value,CidrBlock,AvailabilityZone]" --output table
python verify.py vpc-0123456789abcdef0
pytest -q
```

```bash
export AWS_DEFAULT_REGION=us-east-1 AWS_ACCESS_KEY_ID=testing AWS_SECRET_ACCESS_KEY=testing
export AWS_ENDPOINT_URL=http://127.0.0.1:5000
python network.py --env dev
VPC=vpc-0123456789abcdef0          # the "vpc" value printed above
aws ec2 describe-subnets --filters Name=vpc-id,Values=$VPC --query "Subnets[].[Tags[?Key=='Name']|[0].Value,CidrBlock,AvailabilityZone]" --output table
python verify.py $VPC
pytest -q
```

If the AWS CLI shows its output page by page, add `--no-cli-pager` (or set `AWS_PAGER` to an empty value).

## 4. Azure (needs a subscription; creates billable resources)

Run it from bash (Azure Cloud Shell, WSL or Git Bash) after `az login`. The corrected `azure/vnet.sh` creates the resource group
and the NAT gateway's public IP `pip-nat-dev` first.

```bash
bash azure/vnet.sh
```

Delete everything it made when you are done:

```bash
az group delete -n rg-paddymaddy-dev --yes --no-wait
```
