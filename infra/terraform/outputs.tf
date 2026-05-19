output "vpc_id" {
  description = "VPC ID"
  value       = module.networking.vpc_id
}

output "public_subnets" {
  description = "List of public subnet IDs"
  value       = module.networking.public_subnet_ids
}

output "private_subnets" {
  description = "List of private subnet IDs"
  value       = module.networking.private_subnet_ids
}

output "database_subnet_ids" {
  description = "List of database subnet IDs"
  value       = module.networking.database_subnet_ids
}

output "database_subnet_group_name" {
  description = "Name of the database subnet group"
  value       = module.networking.database_subnet_group_name
}

output "rds_endpoint" {
  description = "RDS cluster writer endpoint"
  value       = module.rds.cluster_endpoint
}

output "rds_reader_endpoint" {
  description = "RDS cluster reader endpoint"
  value       = module.rds.reader_endpoint
}

output "redis_primary_endpoint" {
  description = "ElastiCache Redis primary endpoint"
  value       = module.elasticache.primary_endpoint
}

output "redis_reader_endpoint" {
  description = "ElastiCache Redis reader endpoint"
  value       = module.elasticache.reader_endpoint
}

output "s3_media_bucket_arn" {
  description = "ARN of the S3 media bucket"
  value       = module.s3.media_bucket_arn
}

output "s3_media_bucket_id" {
  description = "ID of the S3 media bucket"
  value       = module.s3.media_bucket_id
}

output "s3_assets_bucket_arn" {
  description = "ARN of the S3 assets bucket"
  value       = module.s3.assets_bucket_id
}

output "s3_logs_bucket_id" {
  description = "ID of the S3 logs bucket"
  value       = module.s3.logs_bucket_id
}

output "cloudfront_media_domain" {
  description = "CloudFront media CDN domain name"
  value       = module.cloudfront.media_cdn_domain
}

output "cloudfront_api_domain" {
  description = "CloudFront API CDN domain name"
  value       = module.cloudfront.api_cdn_domain
}

output "cloudfront_websocket_domain" {
  description = "CloudFront WebSocket CDN domain name"
  value       = module.cloudfront.websocket_cdn_domain
}

output "cloudfront_distribution_ids" {
  description = "CloudFront distribution IDs"
  value       = module.cloudfront.distribution_ids
}

output "eks_cluster_endpoint" {
  description = "EKS cluster API endpoint"
  value       = module.eks.cluster_endpoint
}

output "eks_cluster_name" {
  description = "EKS cluster name"
  value       = module.eks.cluster_name
}

output "eks_cluster_arn" {
  description = "EKS cluster ARN"
  value       = module.eks.cluster_arn
}

output "eks_oidc_provider_arn" {
  description = "EKS OIDC provider ARN for IRSA"
  value       = module.eks.oidc_provider_arn
}

output "eks_node_security_group_id" {
  description = "EKS node security group ID"
  value       = module.eks.node_security_group_id
}

output "eks_service_account_roles" {
  description = "Map of IRSA service account role names to ARNs"
  value       = module.eks.service_account_roles
}

output "sqs_queue_urls" {
  description = "Map of SQS queue names to URLs"
  value       = module.sqs.queue_urls
}

output "sqs_queue_arns" {
  description = "Map of SQS queue names to ARNs"
  value       = module.sqs.queue_arns
}

output "sqs_dlq_arns" {
  description = "Map of SQS DLQ names to ARNs"
  value       = module.sqs.dlq_arns
}

output "waf_acl_arn" {
  description = "WAFv2 web ACL ARN"
  value       = module.waf.web_acl_arn
}

output "waf_acl_id" {
  description = "WAFv2 web ACL ID"
  value       = module.waf.web_acl_id
}

output "monitoring_dashboard_name" {
  description = "CloudWatch dashboard name"
  value       = module.monitoring.dashboard_name
}

output "monitoring_alarm_topic_arn" {
  description = "SNS topic ARN for alarm notifications"
  value       = module.monitoring.alarm_topic_arn
}

output "monitoring_log_group_names" {
  description = "Map of CloudWatch log group names"
  value       = module.monitoring.log_group_names
}

output "monitoring_cloudtrail_arn" {
  description = "CloudTrail trail ARN"
  value       = module.monitoring.cloudtrail_arn
}
