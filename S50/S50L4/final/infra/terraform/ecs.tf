resource "aws_ecr_repository" "api" {
  name                 = "${var.name}-api"
  image_tag_mutability = "IMMUTABLE"
  image_scanning_configuration { scan_on_push = true }
}

resource "aws_ecs_cluster" "main" {
  name = var.name
  setting {
    name  = "containerInsights"
    value = "enhanced"
  }
}

resource "aws_cloudwatch_log_group" "api" {
  name              = "/ecs/${var.name}-api"
  retention_in_days = 30
}

resource "aws_ecs_task_definition" "api" {
  family                   = "${var.name}-api"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = 512
  memory                   = 1024
  execution_role_arn       = aws_iam_role.execution.arn
  task_role_arn            = aws_iam_role.task.arn
  container_definitions = jsonencode([{
    name         = "api"
    image        = var.image
    essential    = true
    portMappings = [{ containerPort = 8000, protocol = "tcp" }]
    environment = [
      { name = "REDIS_URL", value = "rediss://${aws_elasticache_replication_group.cache.primary_endpoint_address}:6379/0" },
      { name = "OTEL_SERVICE_NAME", value = "support-api" }
    ]
    secrets = [{ name = "DATABASE_SECRET", valueFrom = aws_db_instance.postgres.master_user_secret[0].secret_arn }]
    logConfiguration = {
      logDriver = "awslogs"
      options   = { awslogs-group = aws_cloudwatch_log_group.api.name, awslogs-region = var.region, awslogs-stream-prefix = "api" }
    }
  }])
}

resource "aws_ecs_service" "api" {
  name            = "${var.name}-api"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.api.arn
  desired_count   = var.desired_count
  launch_type     = "FARGATE"

  network_configuration {
    subnets         = aws_subnet.private[*].id
    security_groups = [aws_security_group.app.id]
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.tg["blue"].arn
    container_name   = "api"
    container_port   = 8000
    advanced_configuration {
      alternate_target_group_arn = aws_lb_target_group.tg["green"].arn
      production_listener_rule   = aws_lb_listener_rule.production.arn
      test_listener_rule         = aws_lb_listener_rule.test.arn
      role_arn                   = aws_iam_role.ecs_infrastructure.arn
    }
  }

  # ECS-native canary: 10% of traffic to the new revision for 5 minutes, then 100%; keep the old one 15 minutes.
  deployment_configuration {
    strategy             = "CANARY"
    bake_time_in_minutes = 15
    canary_configuration {
      canary_percent              = var.canary_percent
      canary_bake_time_in_minutes = 5
    }
  }

  # Any of these alarms going off during the deployment rolls it back automatically.
  alarms {
    enable      = true
    rollback    = true
    alarm_names = [aws_cloudwatch_metric_alarm.green_5xx.alarm_name, aws_cloudwatch_metric_alarm.green_latency.alarm_name]
  }

  lifecycle { ignore_changes = [task_definition] } # the pipeline deploys new revisions
}
