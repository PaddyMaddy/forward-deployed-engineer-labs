# A VPC with Subnets, Security Groups and a Load Balancer: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match AWS VPC, Azure VNet as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Design and build the network an AI API runs in, and check it automatically the way a security reviewer would.

## What's inside
| Folder / file | What it is |
|---|---|
| `plan.py` | Address plan |
| `network.py` | Builds VPC, subnets, routes, NAT, security groups, ALB |
| `verify.py` | Review rules as code |
| `azure/vnet.sh` | Same design on Azure |
| `tests/` | 4 tests (moto) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Core Cloud Services and Dev, Test and Prod Environments"
- The lecture "Cloud Networking: VPCs, Subnets, Security Groups and Hybrid Links" (VPC theory)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. No AWS account needed: run moto_server and set AWS_ENDPOINT_URL (COMMANDS.md).

## Steps (same order as the video)
1. Read plan.py and run it in your head for 10.20.0.0/16.
2. Read network.py.
3. Build dev with moto_server running.
4. List the subnets with the AWS CLI.
5. Run verify.py, then break a rule on purpose and run it again.
6. Run the tests.

## Expected output
```
$ python network.py --env dev
{
 "vpc": "vpc-743aec6906e3ef32e",
 "subnets": {"public": [2 ids], "app": [2 ids], "data": [2 ids]},
 "nat_gateways": ["nat-6874c3a02bb091ff3"],
 "security_groups": {"alb": "sg-...", "app": "sg-...", "db": "sg-..."},
 "alb_dns": "paddymaddy-dev-alb-1.us-east-1.elb.amazonaws.com",
 "target_group": "targetgroup/paddymaddy-dev-app-tg/5be9c478533432c0"
}
$ aws ec2 describe-subnets --filters Name=vpc-id,Values=vpc-743aec6906e3ef32e --query ... --output table
------------------------------------------------------------
|                      DescribeSubnets                     |
+--------------------------+-----------------+-------------+
|  paddymaddy-dev-public-a |  10.20.0.0/20   |  us-east-1a |
|  paddymaddy-dev-app-a    |  10.20.32.0/20  |  us-east-1a |
|  paddymaddy-dev-data-a   |  10.20.64.0/20  |  us-east-1a |
|  paddymaddy-dev-public-b |  10.20.16.0/20  |  us-east-1b |
|  paddymaddy-dev-app-b    |  10.20.48.0/20  |  us-east-1b |
|  paddymaddy-dev-data-b   |  10.20.80.0/20  |  us-east-1b |
+--------------------------+-----------------+-------------+
$ python verify.py vpc-743aec6906e3ef32e
OK: tiers isolated, only the ALB is open to the internet
$ pytest -q
4 passed
(IDs differ on every run.)
```

## Troubleshooting
- InvalidSubnet.Conflict -> Two subnets overlap: let plan.py compute the CIDRs
- A load balancer cannot be attached to multiple subnets in the same Availability Zone -> Give the ALB one public subnet per AZ
- Instances in app subnets cannot download packages -> The app route table needs 0.0.0.0/0 to a NAT gateway (or use VPC endpoints for AWS services)
- Costs: NAT gateways charge per hour and per GB -> One NAT in dev, one per AZ in prod; add S3/DynamoDB gateway endpoints to keep that traffic off NAT

## Try it yourself
- Add an S3 gateway endpoint to the app route tables.
- Add a rule to verify.py: every subnet has the Environment tag.
- Add IPv6 (dual-stack) to the VPC and the ALB.

## What this lab covers
Design and build the network an AI API runs in, and check it automatically the way a security reviewer would.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Terminal 1: local AWS (leave it running)
3. Terminal 2
4. Azure (needs a subscription; creates billable resources)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- VPC console Resource map of paddymaddy-dev-vpc: the VPC exists only in moto, which has no console
- EC2 load balancer HTTPS:443 listener with an ACM certificate for api.paddymaddy.com: needs the ALB in the real account and a validated certificate for the domain
- Azure CLI run of vnet.sh (VNet, NSG, NAT gateway, Application Gateway Standard_v2): needs an Azure subscription and sign-in and creates billable resources

See `CHANGES.md` for what was corrected compared with the first version of these files.
