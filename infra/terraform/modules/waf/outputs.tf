output "web_acl_arn" {
  description = "CloudFront WAFv2 web ACL ARN"
  value       = aws_wafv2_web_acl.cloudfront.arn
}

output "web_acl_id" {
  description = "CloudFront WAFv2 web ACL ID"
  value       = aws_wafv2_web_acl.cloudfront.id
}

output "regional_web_acl_arn" {
  description = "Regional WAFv2 web ACL ARN"
  value       = aws_wafv2_web_acl.regional.arn
}

output "regional_web_acl_id" {
  description = "Regional WAFv2 web ACL ID"
  value       = aws_wafv2_web_acl.regional.id
}

output "log_group_name" {
  description = "WAF CloudWatch log group name"
  value       = aws_cloudwatch_log_group.waf.name
}

output "allow_ip_set_arn" {
  description = "CloudFront allow IP set ARN"
  value       = aws_wafv2_ip_set.allow_list.arn
}

output "block_ip_set_arn" {
  description = "CloudFront block IP set ARN"
  value       = aws_wafv2_ip_set.block_list.arn
}

output "regional_allow_ip_set_arn" {
  description = "Regional allow IP set ARN"
  value       = aws_wafv2_ip_set.regional_allow_list.arn
}

output "regional_block_ip_set_arn" {
  description = "Regional block IP set ARN"
  value       = aws_wafv2_ip_set.regional_block_list.arn
}

output "bad_paths_regex_set_arn" {
  description = "CloudFront bad paths regex pattern set ARN"
  value       = aws_wafv2_regex_pattern_set.bad_paths.arn
}

output "regional_bad_paths_regex_set_arn" {
  description = "Regional bad paths regex pattern set ARN"
  value       = aws_wafv2_regex_pattern_set.regional_bad_paths.arn
}
