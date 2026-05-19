output "cluster_endpoint" {
  description = "RDS cluster writer endpoint"
  value       = aws_rds_cluster.this.endpoint
}

output "reader_endpoint" {
  description = "RDS cluster reader endpoint"
  value       = aws_rds_cluster.this.reader_endpoint
}

output "cluster_arn" {
  description = "RDS cluster ARN"
  value       = aws_rds_cluster.this.arn
}

output "security_group_id" {
  description = "RDS security group ID"
  value       = aws_security_group.rds.id
}

output "master_password" {
  description = "RDS master password (sensitive)"
  value       = random_password.master.result
  sensitive   = true
}
