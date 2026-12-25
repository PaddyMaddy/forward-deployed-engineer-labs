# Managing Environments and Tracking Cloud Costs: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.
Windows PowerShell first (as in the video), then bash for macOS and Linux.

## 1. Setup

Windows PowerShell:

```powershell
uv venv
.venv\Scripts\activate
uv pip install -r requirements.txt
```

bash:

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

Activate the environment in every terminal you open (terminal 1 and terminal 2), so `python`, `moto_server` and `pytest` come from it.

## 2. Terminal 1: local AWS

```
moto_server -p 5000
```

Wait for `Running on http://127.0.0.1:5000` before you go on. Leave this terminal running.

## 3. Terminal 2

Windows PowerShell:

```powershell
$env:AWS_ENDPOINT_URL="http://127.0.0.1:5000"
python seed_sample_costs.py
python cost_report.py --aws --azure data/azure-cost-export.csv
python budgets.py
python office_hours.py --now 2026-11-30T21:00:00-05:00
python office_hours.py --now 2026-12-01T09:00:00-05:00
pytest -q
```

bash:

```bash
export AWS_ENDPOINT_URL=http://127.0.0.1:5000
python seed_sample_costs.py
python cost_report.py --aws --azure data/azure-cost-export.csv
python budgets.py
python office_hours.py --now 2026-11-30T21:00:00-05:00
python office_hours.py --now 2026-12-01T09:00:00-05:00
pytest -q
```

The scripts set the region and the dummy moto keys themselves (`aws_env.py`). moto keeps everything in memory:
to run the steps again, stop moto (Ctrl+C in terminal 1) and start it again first, or `budgets.py` stops with
"DuplicateRecordException" because the three budgets already exist.

## 4. Real AWS (Cost Explorer calls cost USD 0.01 each)

Activate the Environment tag under Billing and Cost Management > Cost allocation tags first, and sign in with your
own profile (for example `aws sso login --profile paddymaddy-dev`).

Windows PowerShell:

```powershell
Remove-Item Env:AWS_ENDPOINT_URL
$env:USE_REAL_AWS="1"
python cost_report.py --aws --start 2026-11-16 --end 2026-11-30
Remove-Item Env:USE_REAL_AWS
```

bash:

```bash
unset AWS_ENDPOINT_URL
USE_REAL_AWS=1 python cost_report.py --aws --start 2026-11-16 --end 2026-11-30
```

## 5. Azure and Google Cloud

`commands/azure-gcp-budgets.sh` is a reference file, not a script to run as it is: it holds placeholders
(`<subscription-id>`, `<storage-account-resource-id>`, `<billing-account-id>`). After `az login` and
`gcloud auth login`, replace the placeholders with your own IDs and run its commands one at a time
(in bash, Azure Cloud Shell or Google Cloud Shell; in PowerShell, put each command on one line instead of the `\` line breaks).

```bash
az deployment sub create --name paddymaddy-prod-budget --location eastus --template-file commands/budget.bicep
```
