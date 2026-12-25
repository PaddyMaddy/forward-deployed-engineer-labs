# Deploying to Azure, the AWS mapping, and the database cutover

## Azure (infra/main.bicep, .github/workflows/cd.yml)
App Service plan (Linux, P0v3, 2 instances) running the container from Azure Container Registry with the web app's
managed identity (AcrPull); Azure SQL Database (serverless General Purpose) with Microsoft Entra-only authentication;
the app connects with its managed identity (Authentication=Active Directory Default): no passwords anywhere;
Application Insights on a Log Analytics workspace; health check path /healthz. CD runs after a green CI on main,
waits for the "production" environment approval (its token names that environment, so the pipeline identity needs a second
federated credential with the subject repo:<org>/<repo>:environment:production), deploys the template with the new image tag, then smoke-tests /healthz.
AKS is the next step when the client runs more services; the same image deploys there unchanged.

## The same design on AWS (the client's second region)
| Need | Azure (deployed) | AWS equivalent |
|---|---|---|
| Run the container | App Service for Containers (or AKS) | Amazon ECS on AWS Fargate (or Amazon EKS) |
| Image registry | Azure Container Registry | Amazon ECR |
| Database | Azure SQL Database | Amazon RDS for SQL Server |
| No passwords to the DB | Managed identity + Entra-only auth | IAM role for the task + Secrets Manager rotation (RDS SQL Server uses SQL or Kerberos auth) |
| Secrets | Key Vault | AWS Secrets Manager |
| Telemetry | Application Insights / Azure Monitor (OpenTelemetry) | Amazon CloudWatch (OpenTelemetry, through ADOT or sent directly) |
| CI/CD login | GitHub OIDC to Entra ID | GitHub OIDC to an IAM role (aws-actions/configure-aws-credentials) |
| Users' sign-in | Microsoft Entra ID | Keep Entra ID (OIDC) or Amazon Cognito federated to it |

## Database cutover (tools/db_cutover.py --rehearse)
1 freeze catalog edits (read-only banner), 2 copy (production: SqlPackage export/import of a bacpac, or Azure Database
Migration Service), 3 reconcile every table (row counts, row hash, price and stock totals), 4 switch the connection,
5 smoke test, 6 unfreeze. Any mismatch at step 3: roll back (stay on the source, unfreeze) and investigate.
Rehearse until the window is predictable; agree the window with the client before the real night.
