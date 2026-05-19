locals {
  name_prefix        = "${var.project_name}-${var.environment}"
  is_serverless      = var.db_instance_class == "db.serverless"
  is_prod            = var.environment == "prod"
  backup_retention   = var.environment == "prod" ? 35 : 7
  deletion_protection = var.environment == "prod"
}

# Security group for RDS
resource "aws_security_group" "rds" {
  name        = "${local.name_prefix}-rds-sg"
  description = "Security group for RDS Aurora PostgreSQL"
  vpc_id      = var.vpc_id

  ingress {
    description = "PostgreSQL from EKS VPC CIDR"
    from_port   = 5432
    to_port     = 5432
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"] # Overridden by vpc_cidr rule below
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-rds-sg"
    Environment = var.environment
    Project     = var.project_name
  })
}

# Get VPC CIDR for security group rule
data "aws_vpc" "this" {
  id = var.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "eks_vpc_cidr" {
  security_group_id = aws_security_group.rds.id
  description       = "PostgreSQL from VPC CIDR"
  from_port         = 5432
  to_port           = 5432
  protocol          = "tcp"
  cidr_blocks       = [data.aws_vpc.this.cidr_block]
}

# DB cluster parameter group
resource "aws_rds_cluster_parameter_group" "this" {
  name        = "${local.name_prefix}-aurora-pg"
  family      = "aurora-postgresql16"
  description = "Cluster parameter group for ${local.name_prefix}"

  parameter {
    name  = "shared_preload_libraries"
    value = "pg_cron,pg_stat_statements,vector"
  }

  parameter {
    name  = "pg_cron.allow_runtime_modifications"
    value = "1"
  }

  parameter {
    name         = "log_min_duration_statement"
    value        = "1000"
    apply_method = "immediate"
  }

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

# DB parameter group
resource "aws_db_parameter_group" "this" {
  name        = "${local.name_prefix}-aurora-db-pg"
  family      = "aurora-postgresql16"
  description = "DB parameter group for ${local.name_prefix}"

  parameter {
    name  = "work_mem"
    value = "65536"
  }

  parameter {
    name  = "shared_buffers"
    value = "{DBInstanceClassMemory/32768}"
  }

  parameter {
    name  = "effective_cache_size"
    value = "{DBInstanceClassMemory/12288}"
  }

  parameter {
    name  = "maintenance_work_mem"
    value = "2097152"
  }

  parameter {
    name  = "random_page_cost"
    value = "1.1"
  }

  parameter {
    name  = "effective_io_concurrency"
    value = "200"
  }

  parameter {
    name  = "wal_buffers"
    value = "65536"
  }

  parameter {
    name  = "max_parallel_workers_per_gather"
    value = "4"
  }

  parameter {
    name  = "max_parallel_workers"
    value = "8"
  }

  parameter {
    name  = "parallel_tuple_cost"
    value = "0.01"
  }

  parameter {
    name  = "parallel_setup_cost"
    value = "100"
  }

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

# KMS key for RDS encryption
resource "aws_kms_key" "rds" {
  description             = "KMS key for RDS Aurora encryption - ${local.name_prefix}"
  deletion_window_in_days = 30
  enable_key_rotation     = true

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

resource "aws_kms_alias" "rds" {
  name          = "alias/${local.name_prefix}-rds"
  target_key_id = aws_kms_key.rds.key_id
}

# Random password for master
resource "random_password" "master" {
  length  = 24
  special = false
}

# RDS Aurora cluster
resource "aws_rds_cluster" "this" {
  cluster_identifier          = "${local.name_prefix}-aurora-cluster"
  engine                      = "aurora-postgresql"
  engine_version              = "16.4"
  engine_mode                 = local.is_serverless ? "provisioned" : "provisioned"
  database_name               = "platform7963"
  master_username             = "platform_admin"
  master_password             = random_password.master.result
  port                        = 5432
  db_subnet_group_name        = var.database_subnet_group_name
  vpc_security_group_ids      = [aws_security_group.rds.id]
  db_cluster_parameter_group_name = aws_rds_cluster_parameter_group.this.name

  backup_retention_period  = local.backup_retention
  preferred_backup_window  = "03:00-04:00"
  preferred_maintenance_window = "sun:05:00-sun:06:00"
  copy_tags_to_snapshot    = true
  deletion_protection      = local.deletion_protection
  skip_final_snapshot      = !local.deletion_protection
  final_snapshot_identifier = local.deletion_protection ? "${local.name_prefix}-aurora-cluster-final-${formatdate("YYYYMMDDHHmmss", timestamp())}" : null
  storage_encrypted        = true
  kms_key_id               = aws_kms_key.rds.arn

  enabled_cloudwatch_logs_exports = ["postgresql"]

  serverlessv2_scaling_configuration = local.is_serverless ? {
    min_capacity = 0.5
    max_capacity = 8
  } : null

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-aurora-cluster"
    Environment = var.environment
    Project     = var.project_name
  })
}

# RDS Aurora instance
resource "aws_rds_cluster_instance" "writer" {
  count                       = 1
  identifier                  = "${local.name_prefix}-aurora-writer"
  cluster_identifier          = aws_rds_cluster.this.id
  instance_class              = local.is_serverless ? "db.serverless" : var.db_instance_class
  engine                      = aws_rds_cluster.this.engine
  engine_version              = aws_rds_cluster.this.engine_version
  db_parameter_group_name     = aws_db_parameter_group.this.name
  db_subnet_group_name        = var.database_subnet_group_name

  auto_minor_version_upgrade  = true
  monitoring_interval         = 10
  monitoring_role_arn         = aws_iam_role.rds_enhanced_monitoring.arn
  performance_insights_enabled = true
  performance_insights_kms_key_id = aws_kms_key.rds.arn
  performance_insights_retention_period = 7

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-aurora-writer"
    Environment = var.environment
    Project     = var.project_name
  })
}

# Reader instances spread across AZs
resource "aws_rds_cluster_instance" "reader" {
  count                       = var.environment == "prod" ? 2 : 1
  identifier                  = "${local.name_prefix}-aurora-reader-${count.index + 1}"
  cluster_identifier          = aws_rds_cluster.this.id
  instance_class              = local.is_serverless ? "db.serverless" : var.db_instance_class
  engine                      = aws_rds_cluster.this.engine
  engine_version              = aws_rds_cluster.this.engine_version
  db_parameter_group_name     = aws_db_parameter_group.this.name
  db_subnet_group_name        = var.database_subnet_group_name
  preferred_availability_zones = var.environment == "prod" ? [var.availability_zones[count.index % length(var.availability_zones)]] : null

  auto_minor_version_upgrade  = true
  monitoring_interval         = 10
  monitoring_role_arn         = aws_iam_role.rds_enhanced_monitoring.arn
  performance_insights_enabled = true
  performance_insights_kms_key_id = aws_kms_key.rds.arn
  performance_insights_retention_period = 7

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-aurora-reader-${count.index + 1}"
    Environment = var.environment
    Project     = var.project_name
  })
}

# IAM role for enhanced monitoring
resource "aws_iam_role" "rds_enhanced_monitoring" {
  name = "${local.name_prefix}-rds-monitoring-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "monitoring.rds.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })

  managed_policy_arns = ["arn:aws:iam::aws:policy/service-role/AmazonRDSEnhancedMonitoringRole"]

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}
