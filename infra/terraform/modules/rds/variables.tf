variable "environment" {
  description = "Deployment environment"
  type        = string
}

variable "vpc_id" {
  description = "VPC ID"
  type        = string
}

variable "private_subnet_ids" {
  description = "List of private subnet IDs"
  type        = list(string)
}

variable "database_subnet_group_name" {
  description = "Name of the database subnet group"
  type        = string
}

variable "db_instance_class" {
  description = "RDS DB instance class"
  type        = string
  default     = "db.serverless"
}

variable "availability_zones" {
  description = "List of availability zones for reader instance placement"
  type        = list(string)
  default     = ["us-east-1a", "us-east-1b", "us-east-1c"]
}

variable "tags" {
  description = "Additional tags"
  type        = map(string)
  default     = {}
}
