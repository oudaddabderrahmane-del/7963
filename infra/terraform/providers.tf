provider "aws" {
  region = var.aws_region

  assume_role {
    role_arn = var.assume_role_arn != "" ? var.assume_role_arn : null
  }

  default_tags {
    tags = merge(var.tags, {
      Project     = var.project_name
      Environment = var.environment
      ManagedBy   = "Terraform"
    })
  }
}
