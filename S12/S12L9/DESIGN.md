# PaddyMaddy Assistant API: infrastructure design (mini-lab)

## Requirements
- Public HTTPS API for the assistant (FastAPI on port 8000), 50 requests/s at peak, p95 latency under 2 s (LLM time excluded).
- Availability target 99.9% per month in prod; dev and test may be single-AZ.
- Data stays in the US East (N. Virginia) region (us-east-1); all data encrypted at rest and in transit.
- No long-lived keys on servers; every admin action auditable; monthly cost visible per environment.

## Architecture
```
Internet -> ALB (public subnets, 2 AZs, HTTPS:443) -> Auto Scaling group of EC2 (app subnets, IMDSv2, instance role)
                                                         |-> SQS jobs queue (+ DLQ) -> same instances run the worker
                                                         |-> S3 (documents, summaries; SSE-KMS; Block Public Access)
                                                         |-> RDS PostgreSQL 18 (data subnets; Multi-AZ in prod; password managed by RDS)
                                                         |-> Secrets Manager (LLM provider key)
CloudWatch alarms (ALB 5xx, target response time, unhealthy hosts) -> SNS topic -> on-call email
```

## Decisions (short ADRs)
1. EC2 Auto Scaling over containers for this lab: the team knows Linux VMs; containers come later (ECS/Fargate is the next step).
2. Graviton (t4g/m7g): better price-performance for Python services.
3. One NAT gateway per AZ in prod only; dev uses one (cost).
4. RDS manages the master password in Secrets Manager; the app reads it through its role.
5. State file outputs/<env>.json records what deploy.py created; reruns reuse it (the same idea Terraform formalizes).

## Security checklist (check.py automates these)
- [ ] Only the ALB security group is open to 0.0.0.0/0, on 80/443
- [ ] RDS: private, encrypted, Multi-AZ and deletion protection in prod
- [ ] S3: Block Public Access on, default encryption on
- [ ] Launch template: IMDSv2 required, encrypted volumes
- [ ] Auto Scaling group spans 2 AZs and has min 2 instances in prod
- [ ] Alarms exist and notify the on-call topic; every resource has Environment and Project tags

## Runbook
- Deploy / update: `python deploy.py --env prod` (safe to rerun)
- Check: `python check.py --env prod`
- Estimate cost: `python estimate.py --env prod`
- Destroy (dev/test only without --force): `python destroy.py --env dev`
