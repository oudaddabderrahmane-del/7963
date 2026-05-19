output "dashboard_name" {
  description = "CloudWatch dashboard name"
  value       = aws_cloudwatch_dashboard.main.dashboard_name
}

output "alarm_topic_arn" {
  description = "SNS topic ARN for alarm notifications"
  value       = aws_sns_topic.alarms.arn
}

output "log_group_names" {
  description = "Map of CloudWatch log group names"
  value = {
    eks_containers = aws_cloudwatch_log_group.eks_containers.name
    vpc_flow       = aws_cloudwatch_log_group.vpc_flow.name
    rds_logs       = aws_cloudwatch_log_group.rds_logs.name
    cloudtrail     = aws_cloudwatch_log_group.cloudtrail.name
  }
}

output "cloudtrail_arn" {
  description = "CloudTrail trail ARN"
  value       = aws_cloudtrail.this.arn
}

output "cloudtrail_s3_bucket" {
  description = "CloudTrail S3 bucket name"
  value       = aws_s3_bucket.cloudtrail.id
}
