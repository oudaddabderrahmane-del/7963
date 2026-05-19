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

variable "eks_node_instance_types" {
  description = "List of instance types for the services node group"
  type        = list(string)
  default     = ["t3.medium"]
}

variable "eks_desired_size" {
  description = "Desired number of nodes in the services node group"
  type        = number
  default     = 2
}

variable "eks_max_size" {
  description = "Maximum number of nodes in the services node group"
  type        = number
  default     = 5
}

variable "eks_min_size" {
  description = "Minimum number of nodes in the services node group"
  type        = number
  default     = 1
}

variable "tags" {
  description = "Additional tags"
  type        = map(string)
  default     = {}
}
