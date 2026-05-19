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

variable "alarm_email" {
  description = "Email address for alarm notifications"
  type        = string
  default     = "devops@7963.io"
}
