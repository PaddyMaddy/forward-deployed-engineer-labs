# Core Cloud Services and Dev, Test and Prod Environments: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match AWS, Azure, Google Cloud consoles and CLIs as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Set up dev, test and prod environments that are named, tagged and configured consistently, and prove what exists with an inventory.

## What's inside
| Folder / file | What it is |
|---|---|
| `settings.py, config/` | One settings type, one YAML file per environment |
| `bootstrap.py` | Creates and lists the environment's resources |
| `commands/` | The same steps with the AWS, Azure and Google Cloud CLIs |
| `docs/service-map.md` | Which service does the same job on each cloud |
| `tests/` | 3 tests (moto) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Cloud Foundations: AWS, Azure and Google Cloud Concepts" (cloud concepts)
- For the real-cloud part: AWS, Azure and Google Cloud accounts you may create resources in (free plans or credits)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. No cloud account needed: moto_server emulates AWS on your PC. For real clouds, see the last block of COMMANDS.md.

## Steps (same order as the video)
1. Read the service map.
2. Read the three config files and settings.py.
3. Start moto_server and point AWS_ENDPOINT_URL at it.
4. Bootstrap dev and prod; run the inventory.
5. Query the parameters with the AWS CLI.
6. Run the tests.

## Expected output
```
$ python bootstrap.py --env dev
{
 "dev": {
  "bucket": "paddymaddy-dev-artifacts",
  "queue": "paddymaddy-dev-jobs",
  "parameters": "/paddymaddy/dev/*"
 }
}
$ python bootstrap.py --inventory
{
 "dev": ["paddymaddy-dev-artifacts", "paddymaddy-dev-jobs", "parameter/paddymaddy/dev/instance_type"],
 "prod": ["paddymaddy-prod-artifacts", "paddymaddy-prod-jobs", "parameter/paddymaddy/prod/instance_type"]
}
$ aws ssm get-parameters-by-path --path /paddymaddy/prod ...
------------------------------------------------------
|                 GetParametersByPath                |
+--------------------------------------+-------------+
|  /paddymaddy/prod/instance_type      |  m7g.large  |
|  /paddymaddy/prod/min_instances      |  2          |
|  /paddymaddy/prod/max_instances      |  6          |
|  /paddymaddy/prod/log_retention_days |  90         |
+--------------------------------------+-------------+
$ pytest -q
3 passed
```

## Troubleshooting
- botocore.exceptions.NoCredentialsError -> Set AWS_ENDPOINT_URL for moto (aws_env.py adds dummy credentials), or configure a real profile
- BucketAlreadyExists on real AWS -> S3 bucket names are global; add your own suffix in settings.name()
- IllegalLocationConstraintException -> In us-east-1 leave out CreateBucketConfiguration; every other region needs it

## Try it yourself
- Add a 'staging' environment and a check that it matches prod's shape.
- Make bootstrap.py idempotent for the queue tags and parameter tags (run it twice).
- Write the inventory as CSV for a monthly review.

## What this lab covers
Set up dev, test and prod environments that are named, tagged and configured consistently, and prove what exists with an inventory.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Terminal 1: local AWS
3. Terminal 2
4. Real AWS (creates billable resources)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- AWS access portal with three accounts paddymaddy-dev / -test / -prod, Azure subscriptions PaddyMaddy-Dev / -Test / -Prod with rg-paddymaddy-dev, Google Cloud projects pa...
- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
