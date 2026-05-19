variable "environment" {
  description = "Deployment environment"
  type        = string
}

variable "domain_name" {
  description = "Root domain name"
  type        = string
}

variable "media_bucket_id" {
  description = "S3 media bucket ID"
  type        = string
}

variable "media_bucket_regional_domain_name" {
  description = "S3 media bucket regional domain name"
  type        = string
}

variable "waf_acl_arn" {
  description = "WAFv2 web ACL ARN"
  type        = string
  default     = ""
}

variable "acm_certificate_arn" {
  description = "ACM certificate ARN for CloudFront"
  type        = string
  default     = ""
}

variable "api_origin_domain" {
  description = "API origin domain name (ALB or API Gateway)"
  type        = string
  default     = ""
}

variable "tags" {
  description = "Additional tags"
  type        = map(string)
  default     = {}
}
