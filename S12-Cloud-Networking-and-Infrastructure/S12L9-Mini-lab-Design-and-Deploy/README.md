# Design and Deploy Infrastructure for a Production AI API: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match AWS, AWS Cost Explorer, AWS EC2, AWS VPC, Azure, Azure Cost Management, Azure VNet, Google Cloud consoles and CLIs, IAM, RDS, S3, SQS; Azure; GCP, Secrets Manager as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Design, deploy, verify, price and tear down the infrastructure of a production AI API, the way you would hand it to a customer's operations team.

## What's inside
| Folder / file | What it is |
|---|---|
| `DESIGN.md` | The design you defend (start here) |
| `deploy.py, destroy.py` | Deploy and teardown, with a state file in outputs/ |
| `check.py` | Security checklist as code |
| `estimate.py, data/prices.json` | Cost estimate (us-east-1 list prices checked 2026-12-01: confirm with the AWS Pricing Calculator) |
| `network.py, plan.py, verify.py` | Network from the lecture "A VPC with Subnets, Security Groups and a Load Balancer" |
| `tests/` | 4 tests (moto) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "A VPC with Subnets, Security Groups and a Load Balancer", "EC2, S3, RDS, IAM, Secrets Manager and SQS for an AI Service" and "Managing Environments and Tracking Cloud Costs" (this lab joins them)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Practice with moto_server (COMMANDS.md). A real deployment creates billable resources: run destroy.py afterwards.

## Steps (same order as the video)
1. Read DESIGN.md and deploy.py.
2. Deploy dev twice and compare the output.
3. Run the checks for dev; deploy and check prod.
4. Estimate both environments and discuss the dev budget gap.
5. Destroy dev; see prod refuse.
6. Run the tests.

## Expected output
```
$ python deploy.py --env dev
network        created  vpc-e60957690b57e466c (1 NAT)
s3 bucket      created  paddymaddy-dev-assistant-data
sqs queue      created  paddymaddy-dev-jobs
secret         created  paddymaddy-dev/llm-api-key
rds postgres   created  paddymaddy-dev-postgres
iam role       created  paddymaddy-dev-api
launch tmpl    created  paddymaddy-dev-api-lt
autoscaling    created  paddymaddy-dev-api-asg (1-2)
alarms         ensured  3 -> paddymaddy-dev-oncall
done: https://paddymaddy-dev-alb-1.us-east-1.elb.amazonaws.com  (state: outputs/dev.json)
$ python deploy.py --env dev      (second run: every line says 'exists')
$ python check.py --env prod
PASS  network: only the ALB is open to the internet
PASS  rds: private and encrypted
PASS  rds: Multi-AZ and deletion protection (prod)
PASS  s3: Block Public Access fully on
PASS  launch template: IMDSv2 required, encrypted volume
PASS  autoscaling: 2 AZs, min 2 (prod)
PASS  alarms: notify on-call
$ python estimate.py --env dev
EC2 1 x t4g.small                                                  12.26
RDS db.t4g.micro                                                   13.98
Application Load Balancer                                          22.27
NAT gateway x 1                                                    33.75
S3, SQS, Secrets Manager                                            1.43
TOTAL (USD/month, excl. LLM usage, data transfer out, tax)         83.69
$ python estimate.py --env prod  -> TOTAL 572.60
$ python destroy.py --env dev
dev destroyed (vpc-e60957690b57e466c and everything in it); state file removed
$ python destroy.py --env prod
refusing to destroy prod without --force
$ pytest -q
4 passed
```

## Troubleshooting
- deploy.py creates a second VPC -> The state file outputs/<env>.json was deleted or points elsewhere: keep it (in production keep state in a shared, locked place, for example with Terraform)
- destroy.py: DependencyViolation on the VPC -> Something outside the script lives in the VPC (an ENI, an endpoint): delete it, then run destroy again
- The estimate differs from your bill -> Prices are samples and usage is assumed; data transfer and LLM calls are excluded: confirm in the AWS Pricing Calculator
- check.py fails 'autoscaling: 2 AZs, min 2 (prod)' -> Someone scaled prod to 1; set MinSize back to 2 (that is exactly what the check is for)

## Try it yourself
- Bring dev under its 50 USD budget: replace NAT with VPC endpoints for S3, SQS and Secrets Manager, then re-estimate.
- Add an HTTPS listener with an ACM certificate and a check that HTTP redirects to HTTPS.
- Write the same stack in Terraform (see the lecture "Terraform Modules, Variables, State and Environments") and compare the two approaches.

## What this lab covers
Design, deploy, verify, price and tear down the infrastructure of a production AI API, the way you would hand it to a customer's operations team.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Terminal 1: local AWS (moto, with the AWS managed policies loaded)
3. Terminal 2 (activate the same .venv first)
4. Real AWS (billable: NAT gateways, RDS, load balancer, EC2; destroy when done)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Cost: needs a real AWS account with the prod stack running (instances, load balancer, Multi-AZ database, NAT gateways)

See `CHANGES.md` for what was corrected compared with the first version of these files.
