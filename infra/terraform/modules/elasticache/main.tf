locals {
  name_prefix = "${var.project_name}-${var.environment}"
  is_prod     = var.environment == "prod"
  num_shards  = var.environment == "prod" ? 4 : 2
  num_replicas = var.environment == "prod" ? 2 : 1
}

# Security group for Redis
resource "aws_security_group" "redis" {
  name        = "${local.name_prefix}-redis-sg"
  description = "Security group for ElastiCache Redis"
  vpc_id      = var.vpc_id

  ingress {
    description = "Redis from private subnets"
    from_port   = 6379
    to_port     = 6379
    protocol    = "tcp"
    cidr_blocks = [data.aws_vpc.this.cidr_block]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-redis-sg"
    Environment = var.environment
    Project     = var.project_name
  })
}

data "aws_vpc" "this" {
  id = var.vpc_id
}

# KMS key for Redis encryption
resource "aws_kms_key" "redis" {
  description             = "KMS key for ElastiCache Redis encryption - ${local.name_prefix}"
  deletion_window_in_days = 30
  enable_key_rotation     = true

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

resource "aws_kms_alias" "redis" {
  name          = "alias/${local.name_prefix}-redis"
  target_key_id = aws_kms_key.redis.key_id
}

# Parameter group
resource "aws_elasticache_parameter_group" "redis" {
  name        = "${local.name_prefix}-redis-pg"
  family      = "redis7"

  parameter {
    name  = "activerehashing"
    value = "yes"
  }

  parameter {
    name  = "lfu-log-factor"
    value = "10"
  }

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

# Subnet group
resource "aws_elasticache_subnet_group" "redis" {
  name        = "${local.name_prefix}-redis-subnet-group"
  description = "Subnet group for ElastiCache Redis"
  subnet_ids  = var.private_subnet_ids

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

# Redis replication group (cluster mode)
resource "aws_elasticache_replication_group" "redis" {
  replication_group_id          = "${local.name_prefix}-redis"
  description                   = "Redis cluster for ${local.name_prefix}"
  engine                        = "redis"
  engine_version                = "7.1"
  node_type                     = var.cache_node_type
  port                          = 6379
  parameter_group_name          = aws_elasticache_parameter_group.redis.name
  subnet_group_name             = aws_elasticache_subnet_group.redis.name
  security_group_ids            = [aws_security_group.redis.id]
  automatic_failover_enabled    = true
  multi_az_enabled              = local.is_prod
  num_node_groups               = local.num_shards
  replicas_per_node_group       = local.num_replicas
  at_rest_encryption_enabled    = true
  kms_key_id                    = aws_kms_key.redis.arn
  transit_encryption_enabled    = true
  auto_minor_version_upgrade    = true
  apply_immediately             = !local.is_prod
  maintenance_window            = "sun:07:00-sun:08:00"
  snapshot_window               = "05:00-06:00"
  snapshot_retention_limit      = var.environment == "prod" ? 14 : 7
  copy_tags_to_snapshot         = true

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-redis"
    Environment = var.environment
    Project     = var.project_name
  })
}

# Enhanced monitoring: CloudWatch metric alarms for cache health
resource "aws_cloudwatch_metric_alarm" "redis_cpu" {
  alarm_name          = "${local.name_prefix}-redis-cpu-utilization"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 2
  metric_name         = "CPUUtilization"
  namespace           = "AWS/ElastiCache"
  period              = 60
  statistic           = "Average"
  threshold           = 80
  alarm_description   = "Redis CPU utilization exceeds 80%"
  alarm_actions       = var.alarm_actions

  dimensions = {
    CacheClusterId = "${local.name_prefix}-redis"
  }

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

resource "aws_cloudwatch_metric_alarm" "redis_memory" {
  alarm_name          = "${local.name_prefix}-redis-free-memory"
  comparison_operator = "LessThanThreshold"
  evaluation_periods  = 2
  metric_name         = "FreeableMemory"
  namespace           = "AWS/ElastiCache"
  period              = 60
  statistic           = "Average"
  threshold           = 100000000
  alarm_description   = "Redis freeable memory below 100MB"
  alarm_actions       = var.alarm_actions

  dimensions = {
    CacheClusterId = "${local.name_prefix}-redis"
  }

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

resource "aws_cloudwatch_metric_alarm" "redis_connections" {
  alarm_name          = "${local.name_prefix}-redis-curr-connections"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 2
  metric_name         = "CurrConnections"
  namespace           = "AWS/ElastiCache"
  period              = 60
  statistic           = "Average"
  threshold           = 5000
  alarm_description   = "Redis current connections exceeds 5000"
  alarm_actions       = var.alarm_actions

  dimensions = {
    CacheClusterId = "${local.name_prefix}-redis"
  }

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}
