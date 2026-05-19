output "cluster_endpoint" {
  description = "EKS cluster API server endpoint"
  value       = aws_eks_cluster.this.endpoint
}

output "cluster_name" {
  description = "EKS cluster name"
  value       = aws_eks_cluster.this.name
}

output "cluster_arn" {
  description = "EKS cluster ARN"
  value       = aws_eks_cluster.this.arn
}

output "cluster_certificate_authority" {
  description = "EKS cluster certificate authority data"
  value       = aws_eks_cluster.this.certificate_authority[0].data
  sensitive   = true
}

output "oidc_provider_arn" {
  description = "EKS OIDC provider ARN for IRSA"
  value       = aws_iam_openid_connect_provider.eks.arn
}

output "oidc_provider_url" {
  description = "EKS OIDC provider URL"
  value       = aws_iam_openid_connect_provider.eks.url
}

output "node_security_group_id" {
  description = "EKS node security group ID"
  value       = aws_security_group.node.id
}

output "cluster_security_group_id" {
  description = "EKS cluster security group ID"
  value       = aws_security_group.cluster.id
}

output "service_account_roles" {
  description = "Map of IRSA service account role names to ARNs"
  value = {
    s3_access             = aws_iam_role.s3_access.arn
    rds_access            = aws_iam_role.rds_access.arn
    cache_access          = aws_iam_role.cache_access.arn
    sqs_access            = aws_iam_role.sqs_access.arn
    logs_access           = aws_iam_role.logs_access.arn
    cluster_autoscaler    = aws_iam_role.cluster_autoscaler.arn
    lb_controller         = aws_iam_role.lb_controller.arn
  }
}
