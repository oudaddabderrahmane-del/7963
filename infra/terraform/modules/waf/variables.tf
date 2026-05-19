variable "environment" {
  description = "Deployment environment"
  type        = string
}

variable "project_name" {
  description = "Project name"
  type        = string
}

variable "tags" {
  description = "Additional tags"
  type        = map(string)
  default     = {}
}

variable "api_rate_limit" {
  description = "API rate limit per 5-minute window"
  type        = number
  default     = 100
}

variable "alb_arn" {
  description = "ARN of the ALB to associate with the regional WAF ACL"
  type        = string
  default     = ""
}

variable "allow_ip_list" {
  description = "List of IP addresses to allow"
  type        = list(string)
  default     = []
}

variable "block_ip_list" {
  description = "List of IP addresses to block"
  type        = list(string)
  default     = []
}
