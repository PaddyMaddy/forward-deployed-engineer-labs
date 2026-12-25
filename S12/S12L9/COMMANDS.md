# Design and Deploy Infrastructure for a Production AI API: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files
(the folder with deploy.py). The video uses Windows PowerShell; the bash form follows each block for macOS / Linux.

## 1. Setup

```powershell
uv venv
.venv\Scripts\activate
uv pip install -r requirements.txt
```
(without uv: `python -m venv .venv`, `.venv\Scripts\activate`, `pip install -r requirements.txt`)

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

## 2. Terminal 1: local AWS (moto, with the AWS managed policies loaded)

```powershell
$env:MOTO_IAM_LOAD_MANAGED_POLICIES="true"
moto_server -p 5000
```

```bash
MOTO_IAM_LOAD_MANAGED_POLICIES=true moto_server -p 5000
```

## 3. Terminal 2 (activate the same .venv first)

```powershell
$env:AWS_ENDPOINT_URL="http://127.0.0.1:5000"
python deploy.py --env dev
python deploy.py --env dev
python check.py --env dev
python deploy.py --env prod
python check.py --env prod
python estimate.py --env dev
python estimate.py --env prod
python destroy.py --env dev
python destroy.py --env prod
pytest -q
```

```bash
export AWS_ENDPOINT_URL=http://127.0.0.1:5000
python deploy.py --env dev
# ... the same commands as above
pytest -q
```

Region and the dummy moto keys (`testing`) are set by aws_env.py; never put real keys in code.
`python destroy.py --env prod` refuses on purpose; to remove prod from moto as well: `python destroy.py --env prod --force`
(or stop moto_server with Ctrl+C: everything it held is gone).

## 4. Real AWS (billable: NAT gateways, RDS, load balancer, EC2; destroy when done)

```powershell
Remove-Item Env:AWS_ENDPOINT_URL
$env:USE_REAL_AWS="1"; $env:AWS_PROFILE="paddymaddy-dev"
python deploy.py --env dev
python destroy.py --env dev
Remove-Item Env:USE_REAL_AWS, Env:AWS_PROFILE
```

```bash
unset AWS_ENDPOINT_URL
USE_REAL_AWS=1 AWS_PROFILE=paddymaddy-dev python deploy.py --env dev
USE_REAL_AWS=1 AWS_PROFILE=paddymaddy-dev python destroy.py --env dev
```

On a real account use the corrected `destroy.py` from this folder: it releases only the Elastic IPs of the environment's own
NAT gateways, after they are deleted (the original releases every address in the account and fails while a NAT gateway
still holds one). Real deletions are slower than moto: if a subnet or the VPC reports DependencyViolation, wait a few
minutes (instances and load balancer interfaces are still going away), then delete the subnets, the internet gateway and
the VPC that are left in the VPC console (destroy.py stops at the first error and does not resume).
