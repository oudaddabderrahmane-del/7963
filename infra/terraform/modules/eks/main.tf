locals {
  name_prefix = "${var.project_name}-${var.environment}"
  is_prod     = var.environment == "prod"
}

data "aws_caller_identity" "current" {}
data "aws_partition" "current" {}

# EKS cluster IAM role
resource "aws_iam_role" "cluster" {
  name = "${local.name_prefix}-eks-cluster-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "eks.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })

  managed_policy_arns = [
    "arn:${data.aws_partition.current.partition}:iam::aws:policy/AmazonEKSClusterPolicy",
    "arn:${data.aws_partition.current.partition}:iam::aws:policy/AmazonEKSVPCResourceController",
  ]

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

# EKS cluster
resource "aws_eks_cluster" "this" {
  name     = "${local.name_prefix}-eks-cluster"
  role_arn = aws_iam_role.cluster.arn
  version  = "1.29"

  vpc_config {
    subnet_ids              = var.private_subnet_ids
    endpoint_private_access = true
    endpoint_public_access  = true
    public_access_cidrs     = ["0.0.0.0/0"]
    security_group_ids      = [aws_security_group.cluster.id]
  }

  enabled_cluster_log_types = ["api", "audit", "authenticator", "controllerManager", "scheduler"]

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-eks-cluster"
    Environment = var.environment
    Project     = var.project_name
  })
}

# Cluster security group
resource "aws_security_group" "cluster" {
  name        = "${local.name_prefix}-eks-cluster-sg"
  description = "Security group for EKS cluster"
  vpc_id      = var.vpc_id

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-eks-cluster-sg"
    Environment = var.environment
    Project     = var.project_name
  })
}

# OIDC provider for IRSA
data "tls_certificate" "eks" {
  url = aws_eks_cluster.this.identity[0].oidc[0].issuer
}

resource "aws_iam_openid_connect_provider" "eks" {
  client_id_list  = ["sts.amazonaws.com"]
  thumbprint_list = [data.tls_certificate.eks.certificates[0].sha1_fingerprint]
  url             = aws_eks_cluster.this.identity[0].oidc[0].issuer

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-eks-oidc"
    Environment = var.environment
    Project     = var.project_name
  })
}

# IRSA IAM roles for service accounts
locals {
  oidc_provider_arn = aws_iam_openid_connect_provider.eks.arn
  oidc_issuer_url   = replace(aws_iam_openid_connect_provider.eks.url, "https://", "")
}

# S3 access role (media-service)
resource "aws_iam_role" "s3_access" {
  name = "${local.name_prefix}-s3-access"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Federated = local.oidc_provider_arn
        }
        Action = "sts:AssumeRoleWithWebIdentity"
        Condition = {
          StringEquals = {
            "${local.oidc_issuer_url}:sub" : "system:serviceaccount:default:media-service"
            "${local.oidc_issuer_url}:aud" : "sts.amazonaws.com"
          }
        }
      }
    ]
  })

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

resource "aws_iam_policy" "s3_access" {
  name   = "${local.name_prefix}-s3-access-policy"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:DeleteObject",
          "s3:ListBucket",
          "s3:GetObjectTagging",
          "s3:PutObjectTagging"
        ]
        Resource = [
          "arn:aws:s3:::${var.project_name}-media-${var.environment}",
          "arn:aws:s3:::${var.project_name}-media-${var.environment}/*",
          "arn:aws:s3:::${var.project_name}-assets-${var.environment}",
          "arn:aws:s3:::${var.project_name}-assets-${var.environment}/*",
        ]
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "s3_access" {
  role       = aws_iam_role.s3_access.name
  policy_arn = aws_iam_policy.s3_access.arn
}

# RDS access role (all services)
resource "aws_iam_role" "rds_access" {
  name = "${local.name_prefix}-rds-access"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Federated = local.oidc_provider_arn
        }
        Action = "sts:AssumeRoleWithWebIdentity"
        Condition = {
          StringLike = {
            "${local.oidc_issuer_url}:sub" : "system:serviceaccount:*:*"
            "${local.oidc_issuer_url}:aud" : "sts.amazonaws.com"
          }
        }
      }
    ]
  })

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

resource "aws_iam_policy" "rds_access" {
  name   = "${local.name_prefix}-rds-access-policy"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "rds:DescribeDBInstances",
          "rds:DescribeDBClusters",
          "rds:CreateDBInstance",
          "rds:ModifyDBInstance",
          "rds:CreateDBClusterSnapshot",
          "rds:DescribeDBClusterSnapshots"
        ]
        Resource = "*"
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "rds_access" {
  role       = aws_iam_role.rds_access.name
  policy_arn = aws_iam_policy.rds_access.arn
}

# ElastiCache access role (all services)
resource "aws_iam_role" "cache_access" {
  name = "${local.name_prefix}-cache-access"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Federated = local.oidc_provider_arn
        }
        Action = "sts:AssumeRoleWithWebIdentity"
        Condition = {
          StringLike = {
            "${local.oidc_issuer_url}:sub" : "system:serviceaccount:*:*"
            "${local.oidc_issuer_url}:aud" : "sts.amazonaws.com"
          }
        }
      }
    ]
  })

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

resource "aws_iam_policy" "cache_access" {
  name   = "${local.name_prefix}-cache-access-policy"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "elasticache:DescribeCacheClusters",
          "elasticache:DescribeReplicationGroups",
          "elasticache:ListTagsForResource"
        ]
        Resource = "*"
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "cache_access" {
  role       = aws_iam_role.cache_access.name
  policy_arn = aws_iam_policy.cache_access.arn
}

# SQS access role (workers)
resource "aws_iam_role" "sqs_access" {
  name = "${local.name_prefix}-sqs-access"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Federated = local.oidc_provider_arn
        }
        Action = "sts:AssumeRoleWithWebIdentity"
        Condition = {
          StringLike = {
            "${local.oidc_issuer_url}:sub" : "system:serviceaccount:*:*"
            "${local.oidc_issuer_url}:aud" : "sts.amazonaws.com"
          }
        }
      }
    ]
  })

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

resource "aws_iam_policy" "sqs_access" {
  name   = "${local.name_prefix}-sqs-access-policy"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "sqs:SendMessage",
          "sqs:ReceiveMessage",
          "sqs:DeleteMessage",
          "sqs:GetQueueAttributes",
          "sqs:GetQueueUrl",
          "sqs:ChangeMessageVisibility"
        ]
        Resource = "arn:aws:sqs:*:${data.aws_caller_identity.current.account_id}:*"
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "sqs_access" {
  role       = aws_iam_role.sqs_access.name
  policy_arn = aws_iam_policy.sqs_access.arn
}

# CloudWatch logs access role (all services)
resource "aws_iam_role" "logs_access" {
  name = "${local.name_prefix}-logs-access"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Federated = local.oidc_provider_arn
        }
        Action = "sts:AssumeRoleWithWebIdentity"
        Condition = {
          StringLike = {
            "${local.oidc_issuer_url}:sub" : "system:serviceaccount:*:*"
            "${local.oidc_issuer_url}:aud" : "sts.amazonaws.com"
          }
        }
      }
    ]
  })

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

resource "aws_iam_policy" "logs_access" {
  name   = "${local.name_prefix}-logs-access-policy"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents",
          "logs:DescribeLogGroups",
          "logs:DescribeLogStreams",
          "logs:GetLogEvents"
        ]
        Resource = "*"
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "logs_access" {
  role       = aws_iam_role.logs_access.name
  policy_arn = aws_iam_policy.logs_access.arn
}

# Node IAM role
resource "aws_iam_role" "node" {
  name = "${local.name_prefix}-eks-node-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })

  managed_policy_arns = [
    "arn:${data.aws_partition.current.partition}:iam::aws:policy/AmazonEKSWorkerNodePolicy",
    "arn:${data.aws_partition.current.partition}:iam::aws:policy/AmazonEKS_CNI_Policy",
    "arn:${data.aws_partition.current.partition}:iam::aws:policy/AmazonEC2ContainerRegistryReadOnly",
    "arn:${data.aws_partition.current.partition}:iam::aws:policy/AmazonSSMManagedInstanceCore",
  ]

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

# Node security group
resource "aws_security_group" "node" {
  name        = "${local.name_prefix}-eks-node-sg"
  description = "Security group for EKS worker nodes"
  vpc_id      = var.vpc_id

  ingress {
    description     = "Cluster to node communication"
    from_port       = 0
    to_port         = 65535
    protocol        = "tcp"
    security_groups = [aws_security_group.cluster.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-eks-node-sg"
    Environment = var.environment
    Project     = var.project_name
  })
}

resource "aws_vpc_security_group_ingress_rule" "node_self" {
  security_group_id = aws_security_group.node.id
  description       = "Node to node communication"
  from_port         = 0
  to_port           = 65535
  protocol          = "-1"
  referenced_security_group_id = aws_security_group.node.id
}

# Managed node groups
resource "aws_eks_node_group" "services" {
  cluster_name    = aws_eks_cluster.this.name
  node_group_name = "${local.name_prefix}-services"
  node_role_arn   = aws_iam_role.node.arn
  subnet_ids      = var.private_subnet_ids
  instance_types  = [var.eks_node_instance_types[0]]
  disk_size       = 100

  scaling_config {
    desired_size = var.eks_desired_size
    max_size     = var.eks_max_size
    min_size     = var.eks_min_size
  }

  update_config {
    max_unavailable = 1
  }

  labels = {
    "node.kubernetes.io/role" = "services"
  }

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-eks-services"
    Environment = var.environment
    Project     = var.project_name
    "k8s.io/cluster-autoscaler/${aws_eks_cluster.this.name}" = "owned"
    "k8s.io/cluster-autoscaler/enabled" = "true"
  })

  depends_on = [
    aws_iam_role.node,
    aws_eks_cluster.this,
  ]
}

# AI/GPU node group (spot instances)
resource "aws_eks_node_group" "ai" {
  cluster_name    = aws_eks_cluster.this.name
  node_group_name = "${local.name_prefix}-ai"
  node_role_arn   = aws_iam_role.node.arn
  subnet_ids      = var.private_subnet_ids
  instance_types  = ["g4dn.xlarge"]
  disk_size       = 200

  capacity_type = "SPOT"

  scaling_config {
    desired_size = 0
    max_size     = 5
    min_size     = 0
  }

  update_config {
    max_unavailable = 1
  }

  labels = {
    "node.kubernetes.io/role" = "ai"
  }

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-eks-ai"
    Environment = var.environment
    Project     = var.project_name
    "k8s.io/cluster-autoscaler/${aws_eks_cluster.this.name}" = "owned"
    "k8s.io/cluster-autoscaler/enabled" = "true"
  })

  depends_on = [
    aws_iam_role.node,
    aws_eks_cluster.this,
  ]
}

# Media processing node group
resource "aws_eks_node_group" "media" {
  cluster_name    = aws_eks_cluster.this.name
  node_group_name = "${local.name_prefix}-media"
  node_role_arn   = aws_iam_role.node.arn
  subnet_ids      = var.private_subnet_ids
  instance_types  = ["c5.2xlarge"]
  disk_size       = 200

  scaling_config {
    desired_size = 0
    max_size     = 8
    min_size     = 0
  }

  update_config {
    max_unavailable = 1
  }

  labels = {
    "node.kubernetes.io/role" = "media"
  }

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-eks-media"
    Environment = var.environment
    Project     = var.project_name
    "k8s.io/cluster-autoscaler/${aws_eks_cluster.this.name}" = "owned"
    "k8s.io/cluster-autoscaler/enabled" = "true"
  })

  depends_on = [
    aws_iam_role.node,
    aws_eks_cluster.this,
  ]
}

# CloudWatch container insights
resource "aws_cloudwatch_log_group" "containers" {
  name              = "/aws/eks/${local.name_prefix}/containers"
  retention_in_days = var.environment == "prod" ? 90 : 30

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

# Cluster autoscaler IAM role
resource "aws_iam_role" "cluster_autoscaler" {
  name = "${local.name_prefix}-cluster-autoscaler"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Federated = local.oidc_provider_arn
        }
        Action = "sts:AssumeRoleWithWebIdentity"
        Condition = {
          StringEquals = {
            "${local.oidc_issuer_url}:sub" : "system:serviceaccount:kube-system:cluster-autoscaler"
            "${local.oidc_issuer_url}:aud" : "sts.amazonaws.com"
          }
        }
      }
    ]
  })

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

resource "aws_iam_policy" "cluster_autoscaler" {
  name   = "${local.name_prefix}-cluster-autoscaler-policy"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "autoscaling:DescribeAutoScalingGroups",
          "autoscaling:DescribeAutoScalingInstances",
          "autoscaling:DescribeLaunchConfigurations",
          "autoscaling:DescribeTags",
          "autoscaling:SetDesiredCapacity",
          "autoscaling:TerminateInstanceInAutoScalingGroup",
          "ec2:DescribeLaunchTemplateVersions",
          "ec2:DescribeInstanceTypes"
        ]
        Resource = "*"
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "cluster_autoscaler" {
  role       = aws_iam_role.cluster_autoscaler.name
  policy_arn = aws_iam_policy.cluster_autoscaler.arn
}

# AWS Load Balancer Controller IAM role
resource "aws_iam_role" "lb_controller" {
  name = "${local.name_prefix}-lb-controller"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Federated = local.oidc_provider_arn
        }
        Action = "sts:AssumeRoleWithWebIdentity"
        Condition = {
          StringEquals = {
            "${local.oidc_issuer_url}:sub" : "system:serviceaccount:kube-system:aws-load-balancer-controller"
            "${local.oidc_issuer_url}:aud" : "sts.amazonaws.com"
          }
        }
      }
    ]
  })

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}

resource "aws_iam_policy" "lb_controller" {
  name   = "${local.name_prefix}-lb-controller-policy"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "elasticloadbalancing:AddTags",
          "elasticloadbalancing:CreateListener",
          "elasticloadbalancing:CreateLoadBalancer",
          "elasticloadbalancing:CreateRule",
          "elasticloadbalancing:CreateTargetGroup",
          "elasticloadbalancing:DeleteListener",
          "elasticloadbalancing:DeleteLoadBalancer",
          "elasticloadbalancing:DeleteRule",
          "elasticloadbalancing:DeleteTargetGroup",
          "elasticloadbalancing:DeregisterTargets",
          "elasticloadbalancing:DescribeListeners",
          "elasticloadbalancing:DescribeLoadBalancers",
          "elasticloadbalancing:DescribeLoadBalancerAttributes",
          "elasticloadbalancing:DescribeRules",
          "elasticloadbalancing:DescribeSSLPolicies",
          "elasticloadbalancing:DescribeTags",
          "elasticloadbalancing:DescribeTargetGroups",
          "elasticloadbalancing:DescribeTargetGroupAttributes",
          "elasticloadbalancing:DescribeTargetHealth",
          "elasticloadbalancing:ModifyListener",
          "elasticloadbalancing:ModifyLoadBalancerAttributes",
          "elasticloadbalancing:ModifyRule",
          "elasticloadbalancing:ModifyTargetGroup",
          "elasticloadbalancing:ModifyTargetGroupAttributes",
          "elasticloadbalancing:RegisterTargets",
          "elasticloadbalancing:RemoveTags",
          "elasticloadbalancing:SetIpAddressType",
          "elasticloadbalancing:SetSecurityGroups",
          "elasticloadbalancing:SetSubnets",
          "elasticloadbalancing:SetWebACL",
          "ec2:DescribeAccountAttributes",
          "ec2:DescribeAddresses",
          "ec2:DescribeInternetGateways",
          "ec2:DescribeSecurityGroups",
          "ec2:DescribeSubnets",
          "ec2:DescribeVpcs",
          "ec2:DescribeVpcPeeringConnections",
          "ec2:DescribeAvailabilityZones",
          "ec2:DescribeCoipPools",
          "ec2:GetCoipPoolUsage",
          "waf-regional:GetWebACL",
          "waf-regional:GetWebACLForResource",
          "waf-regional:AssociateWebACL",
          "waf-regional:DisassociateWebACL",
          "tag:GetResources",
          "cognito-idp:DescribeUserPoolClient",
          "acm:DescribeCertificate",
          "acm:ListCertificates",
          "iam:CreateServiceLinkedRole",
          "iam:GetServerCertificate",
          "iam:ListServerCertificates"
        ]
        Resource = "*"
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "lb_controller" {
  role       = aws_iam_role.lb_controller.name
  policy_arn = aws_iam_policy.lb_controller.arn
}

# Metrics Server IAM role
resource "aws_iam_role" "metrics_server" {
  name = "${local.name_prefix}-metrics-server"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Federated = local.oidc_provider_arn
        }
        Action = "sts:AssumeRoleWithWebIdentity"
        Condition = {
          StringEquals = {
            "${local.oidc_issuer_url}:sub" : "system:serviceaccount:kube-system:metrics-server"
            "${local.oidc_issuer_url}:aud" : "sts.amazonaws.com"
          }
        }
      }
    ]
  })

  tags = merge(var.tags, {
    Environment = var.environment
    Project     = var.project_name
  })
}
