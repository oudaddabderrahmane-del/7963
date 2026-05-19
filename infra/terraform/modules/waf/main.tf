locals {
  name_prefix = "${var.project_name}-${var.environment}"
  rate_limit  = var.environment == "prod" ? 2000 : 2000
}

# IP set for allow/block lists
resource "aws_wafv2_ip_set" "allow_list" {
  name        = "${local.name_prefix}-allow-ip-set"
  description = "IP allow list for ${local.name_prefix}"
  scope       = "CLOUDFRONT"
  ip_address_version = "IPV4"
  addresses   = var.allow_ip_list
}

resource "aws_wafv2_ip_set" "block_list" {
  name        = "${local.name_prefix}-block-ip-set"
  description = "IP block list for ${local.name_prefix}"
  scope       = "CLOUDFRONT"
  ip_address_version = "IPV4"
  addresses   = var.block_ip_list
}

# Regex pattern set for bad path patterns
resource "aws_wafv2_regex_pattern_set" "bad_paths" {
  name        = "${local.name_prefix}-bad-paths"
  description = "Bad path patterns for ${local.name_prefix}"
  scope       = "CLOUDFRONT"

  regular_expression {
    regex_string = "/wp-.*"
  }
  regular_expression {
    regex_string = "/(admin|administrator)"
  }
  regular_expression {
    regex_string = "/\\.env"
  }
  regular_expression {
    regex_string = "/(backup|backup-.*)"
  }
  regular_expression {
    regex_string = "/(config|configuration)\\.(php|asp|aspx|jsp)"
  }
  regular_expression {
    regex_string = "/(sql|mysql|phpmyadmin|pma)"
  }
  regular_expression {
    regex_string = "/\\.git"
  }
}

# Regional IP set
resource "aws_wafv2_ip_set" "regional_allow_list" {
  name        = "${local.name_prefix}-regional-allow-ip-set"
  description = "Regional IP allow list for ${local.name_prefix}"
  scope       = "REGIONAL"
  ip_address_version = "IPV4"
  addresses   = var.allow_ip_list
}

resource "aws_wafv2_ip_set" "regional_block_list" {
  name        = "${local.name_prefix}-regional-block-ip-set"
  description = "Regional IP block list for ${local.name_prefix}"
  scope       = "REGIONAL"
  ip_address_version = "IPV4"
  addresses   = var.block_ip_list
}

resource "aws_wafv2_regex_pattern_set" "regional_bad_paths" {
  name        = "${local.name_prefix}-regional-bad-paths"
  description = "Regional bad path patterns for ${local.name_prefix}"
  scope       = "REGIONAL"

  regular_expression {
    regex_string = "/wp-.*"
  }
  regular_expression {
    regex_string = "/(admin|administrator)"
  }
  regular_expression {
    regex_string = "/\\.env"
  }
  regular_expression {
    regex_string = "/(backup|backup-.*)"
  }
  regular_expression {
    regex_string = "/(config|configuration)\\.(php|asp|aspx|jsp)"
  }
  regular_expression {
    regex_string = "/(sql|mysql|phpmyadmin|pma)"
  }
  regular_expression {
    regex_string = "/\\.git"
  }
}

# WAFv2 Web ACL for CloudFront
resource "aws_wafv2_web_acl" "cloudfront" {
  name        = "${local.name_prefix}-cf-web-acl"
  description = "WAFv2 web ACL for CloudFront - ${local.name_prefix}"
  scope       = "CLOUDFRONT"

  default_action {
    allow {}
  }

  rule {
    name     = "rate-limit"
    priority = 1
    action {
      block {}
    }
    statement {
      rate_based_statement {
        limit              = local.rate_limit
        aggregate_key_type = "IP"
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}RateLimit"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "sql-injection"
    priority = 2
    action {
      block {}
    }
    statement {
      or_statement {
        statement {
          sql_injection_match_statement {
            field_to_match {
              body {}
            }
            text_transformation {
              priority = 0
              type     = "URL_DECODE"
            }
            text_transformation {
              priority = 1
              type     = "HTML_ENTITY_DECODE"
            }
          }
        }
        statement {
          sql_injection_match_statement {
            field_to_match {
              query_string {}
            }
            text_transformation {
              priority = 0
              type     = "URL_DECODE"
            }
            text_transformation {
              priority = 1
              type     = "HTML_ENTITY_DECODE"
            }
          }
        }
        statement {
          sql_injection_match_statement {
            field_to_match {
              uri_path {}
            }
            text_transformation {
              priority = 0
              type     = "URL_DECODE"
            }
            text_transformation {
              priority = 1
              type     = "HTML_ENTITY_DECODE"
            }
          }
        }
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}SQLInjection"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "xss"
    priority = 3
    action {
      block {}
    }
    statement {
      or_statement {
        statement {
          xss_match_statement {
            field_to_match {
              body {}
            }
            text_transformation {
              priority = 0
              type     = "URL_DECODE"
            }
            text_transformation {
              priority = 1
              type     = "HTML_ENTITY_DECODE"
            }
          }
        }
        statement {
          xss_match_statement {
            field_to_match {
              query_string {}
            }
            text_transformation {
              priority = 0
              type     = "URL_DECODE"
            }
            text_transformation {
              priority = 1
              type     = "HTML_ENTITY_DECODE"
            }
          }
        }
        statement {
          xss_match_statement {
            field_to_match {
              uri_path {}
            }
            text_transformation {
              priority = 0
              type     = "URL_DECODE"
            }
            text_transformation {
              priority = 1
              type     = "HTML_ENTITY_DECODE"
            }
          }
        }
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}XSS"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "aws-managed-common-rules"
    priority = 10
    override_action {
      none {}
    }
    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesCommonRuleSet"
        vendor_name = "AWS"
        managed_rule_group_configs {
          aws_managed_rules_atp_rule_set {
            login_path = "/api/v1/auth/login"
          }
        }
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}AWSCommonRules"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "aws-admin-protection"
    priority = 20
    override_action {
      none {}
    }
    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesAdminProtectionRuleSet"
        vendor_name = "AWS"
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}AdminProtection"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "aws-known-bad-inputs"
    priority = 30
    override_action {
      none {}
    }
    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesKnownBadInputsRuleSet"
        vendor_name = "AWS"
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}KnownBadInputs"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "aws-ip-reputation"
    priority = 40
    override_action {
      none {}
    }
    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesAmazonIpReputationList"
        vendor_name = "AWS"
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}IPReputation"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "aws-bot-control"
    priority = 50
    override_action {
      none {}
    }
    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesBotControlRuleSet"
        vendor_name = "AWS"
        managed_rule_group_configs {
          aws_managed_rules_bot_control_rule_set {
            inspection_level = "COMMON"
          }
        }
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}BotControl"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "block-no-user-agent"
    priority = 60
    action {
      block {}
    }
    statement {
      not_statement {
        statement {
          byte_match_statement {
            field_to_match {
              single_header {
                name = "user-agent"
              }
            }
            positional_constraint = "CONTAINS"
            search_string         = "."
            text_transformation {
              priority = 0
              type     = "LOWERCASE"
            }
          }
        }
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}NoUserAgent"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "block-bad-paths"
    priority = 70
    action {
      block {}
    }
    statement {
      regex_pattern_set_reference_statement {
        arn = aws_wafv2_regex_pattern_set.bad_paths.arn
        field_to_match {
          uri_path {}
        }
        text_transformation {
          priority = 0
          type     = "LOWERCASE"
        }
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}BadPaths"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "block-ip-list"
    priority = 75
    action {
      block {}
    }
    statement {
      ip_set_reference_statement {
        arn = aws_wafv2_ip_set.block_list.arn
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}BlockIPList"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "api-rate-limit"
    priority = 80
    action {
      block {}
    }
    statement {
      rate_based_statement {
        limit              = var.api_rate_limit
        aggregate_key_type = "IP"
        scope_down_statement {
          byte_match_statement {
            field_to_match { uri_path {} }
            positional_constraint = "STARTS_WITH"
            search_string         = "/api/v1/"
            text_transformation {
              priority = 0
              type     = "LOWERCASE"
            }
          }
        }
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}ApiRateLimit"
      sampled_requests_enabled  = true
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name               = "${local.name_prefix}WAFCF"
    sampled_requests_enabled  = true
  }

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-cf-web-acl"
    Environment = var.environment
    Project     = var.project_name
  })
}

# WAFv2 Web ACL for Regional (ALB/API Gateway)
resource "aws_wafv2_web_acl" "regional" {
  name        = "${local.name_prefix}-regional-web-acl"
  description = "WAFv2 regional web ACL for ${local.name_prefix}"
  scope       = "REGIONAL"

  default_action {
    allow {}
  }

  rule {
    name     = "regional-rate-limit"
    priority = 1
    action {
      block {}
    }
    statement {
      rate_based_statement {
        limit              = local.rate_limit
        aggregate_key_type = "IP"
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}RegionalRateLimit"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "regional-sql-injection"
    priority = 2
    action {
      block {}
    }
    statement {
      or_statement {
        statement {
          sql_injection_match_statement {
            field_to_match {
              body {}
            }
            text_transformation {
              priority = 0
              type     = "URL_DECODE"
            }
            text_transformation {
              priority = 1
              type     = "HTML_ENTITY_DECODE"
            }
          }
        }
        statement {
          sql_injection_match_statement {
            field_to_match {
              query_string {}
            }
            text_transformation {
              priority = 0
              type     = "URL_DECODE"
            }
            text_transformation {
              priority = 1
              type     = "HTML_ENTITY_DECODE"
            }
          }
        }
        statement {
          sql_injection_match_statement {
            field_to_match {
              uri_path {}
            }
            text_transformation {
              priority = 0
              type     = "URL_DECODE"
            }
            text_transformation {
              priority = 1
              type     = "HTML_ENTITY_DECODE"
            }
          }
        }
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}RegionalSQLInjection"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "regional-xss"
    priority = 3
    action {
      block {}
    }
    statement {
      or_statement {
        statement {
          xss_match_statement {
            field_to_match {
              body {}
            }
            text_transformation {
              priority = 0
              type     = "URL_DECODE"
            }
            text_transformation {
              priority = 1
              type     = "HTML_ENTITY_DECODE"
            }
          }
        }
        statement {
          xss_match_statement {
            field_to_match {
              query_string {}
            }
            text_transformation {
              priority = 0
              type     = "URL_DECODE"
            }
            text_transformation {
              priority = 1
              type     = "HTML_ENTITY_DECODE"
            }
          }
        }
        statement {
          xss_match_statement {
            field_to_match {
              uri_path {}
            }
            text_transformation {
              priority = 0
              type     = "URL_DECODE"
            }
            text_transformation {
              priority = 1
              type     = "HTML_ENTITY_DECODE"
            }
          }
        }
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}RegionalXSS"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "regional-common-rules"
    priority = 10
    override_action {
      none {}
    }
    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesCommonRuleSet"
        vendor_name = "AWS"
        managed_rule_group_configs {
          aws_managed_rules_atp_rule_set {
            login_path = "/api/v1/auth/login"
          }
        }
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}RegionalCommon"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "regional-admin-protection"
    priority = 20
    override_action {
      none {}
    }
    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesAdminProtectionRuleSet"
        vendor_name = "AWS"
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}RegionalAdminProtection"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "regional-known-bad-inputs"
    priority = 30
    override_action {
      none {}
    }
    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesKnownBadInputsRuleSet"
        vendor_name = "AWS"
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}RegionalKnownBadInputs"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "regional-ip-reputation"
    priority = 40
    override_action {
      none {}
    }
    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesAmazonIpReputationList"
        vendor_name = "AWS"
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}RegionalIPRep"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "regional-bot-control"
    priority = 50
    override_action {
      none {}
    }
    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesBotControlRuleSet"
        vendor_name = "AWS"
        managed_rule_group_configs {
          aws_managed_rules_bot_control_rule_set {
            inspection_level = "COMMON"
          }
        }
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}RegionalBotControl"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "regional-block-no-user-agent"
    priority = 60
    action {
      block {}
    }
    statement {
      not_statement {
        statement {
          byte_match_statement {
            field_to_match {
              single_header {
                name = "user-agent"
              }
            }
            positional_constraint = "CONTAINS"
            search_string         = "."
            text_transformation {
              priority = 0
              type     = "LOWERCASE"
            }
          }
        }
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}RegionalNoUserAgent"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "regional-block-bad-paths"
    priority = 70
    action {
      block {}
    }
    statement {
      regex_pattern_set_reference_statement {
        arn = aws_wafv2_regex_pattern_set.regional_bad_paths.arn
        field_to_match {
          uri_path {}
        }
        text_transformation {
          priority = 0
          type     = "LOWERCASE"
        }
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}RegionalBadPaths"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "regional-block-ip-list"
    priority = 75
    action {
      block {}
    }
    statement {
      ip_set_reference_statement {
        arn = aws_wafv2_ip_set.regional_block_list.arn
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}RegionalBlockIPList"
      sampled_requests_enabled  = true
    }
  }

  rule {
    name     = "regional-api-rate-limit"
    priority = 80
    action {
      block {}
    }
    statement {
      rate_based_statement {
        limit              = var.api_rate_limit
        aggregate_key_type = "IP"
        scope_down_statement {
          byte_match_statement {
            field_to_match { uri_path {} }
            positional_constraint = "STARTS_WITH"
            search_string         = "/api/v1/"
            text_transformation {
              priority = 0
              type     = "LOWERCASE"
            }
          }
        }
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "${local.name_prefix}RegionalApiRateLimit"
      sampled_requests_enabled  = true
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name               = "${local.name_prefix}WAFRegional"
    sampled_requests_enabled  = true
  }

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-regional-web-acl"
    Environment = var.environment
    Project     = var.project_name
  })
}

# CloudWatch log group for WAF logs
resource "aws_cloudwatch_log_group" "waf" {
  name              = "/aws/wafv2/${local.name_prefix}"
  retention_in_days = var.environment == "prod" ? 90 : 30
  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-waf-logs"
    Environment = var.environment
    Project     = var.project_name
  })
}

# WAF logging configuration for CloudFront ACL
resource "aws_wafv2_web_acl_logging_configuration" "cloudfront" {
  log_destination_configs = [aws_cloudwatch_log_group.waf.arn]
  resource_arn            = aws_wafv2_web_acl.cloudfront.arn
}

# WAF logging configuration for Regional ACL
resource "aws_wafv2_web_acl_logging_configuration" "regional" {
  log_destination_configs = [aws_cloudwatch_log_group.waf.arn]
  resource_arn            = aws_wafv2_web_acl.regional.arn
}

# WAF association with ALB (only if ARN provided)
resource "aws_wafv2_web_acl_association" "alb" {
  count        = var.alb_arn != "" ? 1 : 0
  resource_arn = var.alb_arn
  web_acl_arn  = aws_wafv2_web_acl.regional.arn
}
