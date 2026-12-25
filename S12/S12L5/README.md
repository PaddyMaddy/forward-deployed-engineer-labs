# EC2, S3, RDS, IAM, Secrets Manager and SQS for an AI Service: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match AWS EC2, S3, RDS, IAM, Secrets Manager, SQS; Azure; GCP as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Create and connect the AWS services an AI service needs, with no keys on servers, nothing public that should not be, and every permission justified.

## What's inside
| Folder / file | What it is |
|---|---|
| `services.py` | Creates everything (uses network.py from the lecture "A VPC with Subnets, Security Groups and a Load Balancer") |
| `worker.py, submit.py` | The summary service and its client |
| `policy_lint.py` | Least-privilege check |
| `docs/azure-gcp-equivalents.md` | The same design on Azure and Google Cloud |
| `data/` | Sample document |
| `tests/` | 4 tests (moto) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "A VPC with Subnets, Security Groups and a Load Balancer" (the network this builds on: network.py and plan.py are included)
- The lecture "A Webhook Receiver with Idempotency Keys, Backoff and a DLQ" (queues and DLQs)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Run moto_server with MOTO_IAM_LOAD_MANAGED_POLICIES=true and set AWS_ENDPOINT_URL (COMMANDS.md). On a real account this creates billable resources (RDS, NAT, EC2): delete them afterwards.

## Steps (same order as the video)
1. Read services.py section by section.
2. Create the services against moto_server.
3. Lint the role.
4. Submit the sample document and run the worker once.
5. Read the summary and the database settings with the AWS CLI.
6. Run the tests.

## Expected output
```
$ python services.py --env dev
{
 "bucket": "paddymaddy-dev-summaries",
 "queue": "paddymaddy-dev-summary-jobs",
 "dlq": "paddymaddy-dev-summary-jobs-dlq",
 "llm_secret": "paddymaddy-dev/llm-api-key",
 "db": {"id": "paddymaddy-dev-postgres", "engine": "postgres 18.4", "class": "db.t4g.micro", "public": false, "encrypted": true, "multi_az": false, "master_secret": "rds!db-..."},
 "role": "paddymaddy-dev-summary-worker",
 "instance": {"id": "i-...", "type": "t4g.small", "ami": "ami-...", "imdsv2": "required"}
}
$ python policy_lint.py paddymaddy-dev-summary-worker
OK: paddymaddy-dev-summary-worker has no wildcard or sensitive permissions
$ python worker.py --env dev --once
summary written: summaries/vpn-incident-review.json
{"doc": "docs/vpn-incident-review.md", "summary": "Between Monday and Wednesday, 37 users reported that the VPN dropped every few minutes. The cause was an expired VPN profile pushed to laptops on Sunday night.", "requested_by": "lead-engineer@example.com"}
$ aws rds describe-db-instances --query "DBInstances[].[...]" --output table
----------------------------------------------------------------------------------
|                               DescribeDBInstances                              |
+--------------------------+-----------+-------+---------------+--------+--------+
|  paddymaddy-dev-postgres |  postgres |  18.4 |  db.t4g.micro |  False |  True  |
+--------------------------+-----------+-------+---------------+--------+--------+
$ pytest -q
4 passed
```

## Troubleshooting
- NoSuchEntity: Policy arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore does not exist -> Start moto_server with MOTO_IAM_LOAD_MANAGED_POLICIES=true (real AWS has it)
- AccessDenied in worker.py on real AWS -> The role allows only docs/*, releases/* (read) and summaries/* (write) in this bucket; check the key prefix
- Cannot connect to the database from your laptop -> By design: it is private. Connect from the instance through Session Manager, or use a bastion / VPN
- InvalidParameterCombination for the DB class -> db.t4g.* needs Graviton-supported engines and regions; pick db.t3.micro if your region lacks t4g

## Try it yourself
- Turn on automatic rotation for the LLM key secret with a rotation Lambda.
- Replace the single EC2 instance with an Auto Scaling group behind the ALB (see the mini-lab).
- Add a VPC endpoint for Secrets Manager so the worker never leaves the VPC.

## What this lab covers
Create and connect the AWS services an AI service needs, with no keys on servers, nothing public that should not be, and every permission justified.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Terminal 1: local AWS
3. Terminal 2

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- RDS console Configuration (Credentials management: Managed in AWS Secrets Manager) and EC2 Connect > Session Manager need a real RDS instance and EC2 worker in the lab a...
- Session Manager shell: curl to IMDS without a token (401) needs the real instance

See `CHANGES.md` for what was corrected compared with the first version of these files.
