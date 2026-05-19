module "networking" {
  source            = "./modules/networking"
  vpc_cidr          = var.vpc_cidr
  availability_zones = var.availability_zones
  environment       = var.environment
  project_name      = var.project_name
  tags              = var.tags
}

module "rds" {
  source                    = "./modules/rds"
  environment               = var.environment
  vpc_id                    = module.networking.vpc_id
  private_subnet_ids        = module.networking.private_subnet_ids
  database_subnet_group_name = module.networking.database_subnet_group_name
  db_instance_class         = var.db_instance_class
  tags                      = var.tags
}

module "elasticache" {
  source             = "./modules/elasticache"
  environment        = var.environment
  vpc_id             = module.networking.vpc_id
  private_subnet_ids = module.networking.private_subnet_ids
  cache_node_type    = var.cache_node_type
  tags               = var.tags
}

module "s3" {
  source       = "./modules/s3"
  environment  = var.environment
  project_name = var.project_name
  tags         = var.tags
}

module "cloudfront" {
  source                            = "./modules/cloudfront"
  environment                       = var.environment
  domain_name                       = var.domain_name
  media_bucket_id                   = module.s3.media_bucket_id
  media_bucket_regional_domain_name = module.s3.media_bucket_regional_domain_name
  waf_acl_arn                       = module.waf.web_acl_arn
  acm_certificate_arn               = var.acm_certificate_arn
  tags                              = var.tags
}

module "eks" {
  source                = "./modules/eks"
  environment           = var.environment
  vpc_id                = module.networking.vpc_id
  private_subnet_ids    = module.networking.private_subnet_ids
  eks_node_instance_types = var.eks_node_instance_types
  eks_desired_size      = var.eks_desired_size
  eks_max_size          = var.eks_max_size
  eks_min_size          = var.eks_min_size
  tags                  = var.tags
}

module "sqs" {
  source       = "./modules/sqs"
  environment  = var.environment
  project_name = var.project_name
  tags         = var.tags
}

module "waf" {
  source        = "./modules/waf"
  environment   = var.environment
  project_name  = var.project_name
  tags          = var.tags
  api_rate_limit = var.api_rate_limit
}

module "monitoring" {
  source       = "./modules/monitoring"
  environment  = var.environment
  project_name = var.project_name
  tags         = var.tags
  alarm_email  = var.alarm_email
}
