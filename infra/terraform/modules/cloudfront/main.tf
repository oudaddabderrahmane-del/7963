locals {
  name_prefix = "${var.project_name}-${var.environment}"
  media_domain = "media.${var.domain_name}"
  api_domain   = "api.${var.domain_name}"
  ws_domain    = "ws.${var.domain_name}"
}

# Origin Access Control for S3
resource "aws_cloudfront_origin_access_control" "media" {
  name                              = "${local.name_prefix}-media-oac"
  description                       = "OAC for media S3 bucket"
  origin_access_control_origin_type = "s3"
  signing_behavior                  = "always"
  signing_protocol                  = "sigv4"
}

# Lambda@Edge for viewer-location-based origin selection
resource "aws_cloudfront_function" "viewer_location_origin" {
  name    = "${local.name_prefix}-viewer-location-origin"
  runtime = "cloudfront-js-2.0"
  comment = "Route requests to nearest origin based on viewer country"
  code    = <<-EOT
function handler(event) {
  var request = event.request;
  var headers = request.headers;
  var country = 'US';
  if (headers['cloudfront-viewer-country']) {
    country = headers['cloudfront-viewer-country'].value;
  }
  var euList = ['GB','DE','FR','IT','ES','NL','BE','SE','DK','FI','NO','PL','AT','CH','IE','PT','GR','CZ','RO','HU'];
  var apList = ['JP','KR','SG','AU','NZ','IN','ID','MY','TH','VN','PH','HK','TW'];
  if (euList.indexOf(country) >= 0) {
    request.headers['x-origin-region'] = {value: 'eu-west'};
  } else if (apList.indexOf(country) >= 0) {
    request.headers['x-origin-region'] = {value: 'ap-southeast'};
  } else {
    request.headers['x-origin-region'] = {value: 'us-east'};
  }
  return request;
}
EOT
}

# Origin groups with primary/fallback per region
resource "aws_cloudfront_origin_group" "multi_region" {
  origin_group_id = "global-origin-group"
  failover_criteria {
    status_codes = [403, 404, 500, 502, 503]
  }
  member {
    origin_id = "primary-us-east"
  }
  member {
    origin_id = "fallback-eu-west"
  }
}

# Media CDN
resource "aws_cloudfront_distribution" "media" {
  enabled             = true
  is_ipv6_enabled     = true
  comment             = "Media CDN for ${local.name_prefix}"
  default_root_object = "index.html"
  price_class         = "PriceClass_All"

  aliases = [local.media_domain]

  origin {
    domain_name              = var.media_bucket_regional_domain_name
    origin_id                = "media-s3-origin"
    origin_access_control_id = aws_cloudfront_origin_access_control.media.id
  }

  default_cache_behavior {
    target_origin_id       = "media-s3-origin"
    viewer_protocol_policy = "redirect-to-https"
    compress               = true
    allowed_methods        = ["GET", "HEAD", "PUT", "POST", "DELETE"]
    cached_methods         = ["GET", "HEAD"]
    smooth_streaming       = false

    default_ttl = 3600
    max_ttl     = 86400
    min_ttl     = 0

    forwarded_values {
      query_string = false
      headers      = ["Origin", "Access-Control-Request-Headers", "Access-Control-Request-Method"]

      cookies {
        forward = "none"
      }
    }
  }

  ordered_cache_behavior {
    path_pattern           = "/static/*"
    target_origin_id       = "media-s3-origin"
    viewer_protocol_policy = "redirect-to-https"
    compress               = true
    allowed_methods        = ["GET", "HEAD"]
    cached_methods         = ["GET", "HEAD"]

    default_ttl = 86400
    max_ttl     = 31536000
    min_ttl     = 0

    forwarded_values {
      query_string = false
      headers      = ["Origin"]

      cookies {
        forward = "none"
      }
    }
  }

  custom_error_response {
    error_code         = 403
    response_code      = 200
    response_page_path = "/index.html"
  }

  custom_error_response {
    error_code         = 404
    response_code      = 200
    response_page_path = "/index.html"
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  viewer_certificate {
    acm_certificate_arn      = var.acm_certificate_arn
    ssl_support_method        = "sni-only"
    minimum_protocol_version  = "TLSv1.2_2021"
  }

  web_acl_id = var.waf_acl_arn

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-media-cdn"
    Environment = var.environment
    Project     = var.project_name
  })
}

# S3 bucket policy allowing CloudFront OAC to access media bucket
data "aws_iam_policy_document" "media_bucket_policy" {
  statement {
    actions   = ["s3:GetObject"]
    resources = ["arn:aws:s3:::${var.media_bucket_id}/*"]

    principals {
      type        = "Service"
      identifiers = ["cloudfront.amazonaws.com"]
    }

    condition {
      test     = "StringEquals"
      variable = "AWS:SourceArn"
      values   = [aws_cloudfront_distribution.media.arn]
    }
  }
}

resource "aws_s3_bucket_policy" "media" {
  bucket = var.media_bucket_id
  policy = data.aws_iam_policy_document.media_bucket_policy.json
}

# API CDN
resource "aws_cloudfront_distribution" "api" {
  enabled             = true
  is_ipv6_enabled     = true
  comment             = "API CDN for ${local.name_prefix}"
  price_class         = "PriceClass_100"

  aliases = [local.api_domain]

  origin {
    domain_name = var.api_origin_domain
    origin_id   = "api-origin"

    custom_origin_config {
      http_port              = 80
      https_port             = 443
      origin_protocol_policy = "https-only"
      origin_ssl_protocols   = ["TLSv1.2"]
    }
  }

  default_cache_behavior {
    target_origin_id       = "api-origin"
    viewer_protocol_policy = "redirect-to-https"
    compress               = true
    allowed_methods        = ["DELETE", "GET", "HEAD", "OPTIONS", "PATCH", "POST", "PUT"]
    cached_methods         = ["GET", "HEAD"]
    smooth_streaming       = false

    default_ttl = 0
    max_ttl     = 0
    min_ttl     = 0

    forwarded_values {
      query_string = true
      headers      = ["*"]

      cookies {
        forward = "all"
      }
    }

    function_association {
      event_type   = "viewer-request"
      function_arn = aws_cloudfront_function.viewer_location_origin.arn
    }
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  viewer_certificate {
    acm_certificate_arn      = var.acm_certificate_arn
    ssl_support_method        = "sni-only"
    minimum_protocol_version  = "TLSv1.2_2021"
  }

  web_acl_id = var.waf_acl_arn

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-api-cdn"
    Environment = var.environment
    Project     = var.project_name
  })
}

# WebSocket CDN
resource "aws_cloudfront_distribution" "websocket" {
  enabled             = true
  is_ipv6_enabled     = true
  comment             = "WebSocket CDN for ${local.name_prefix}"
  price_class         = "PriceClass_100"
  http_version        = "http2"

  aliases = [local.ws_domain]

  origin {
    domain_name = var.api_origin_domain
    origin_id   = "websocket-origin"

    custom_origin_config {
      http_port              = 80
      https_port             = 443
      origin_protocol_policy = "https-only"
      origin_ssl_protocols   = ["TLSv1.2"]
    }
  }

  default_cache_behavior {
    target_origin_id       = "websocket-origin"
    viewer_protocol_policy = "redirect-to-https"
    compress               = false
    allowed_methods        = ["GET", "HEAD", "OPTIONS"]
    cached_methods         = ["GET", "HEAD"]
    smooth_streaming       = false

    default_ttl = 0
    max_ttl     = 0
    min_ttl     = 0

    forwarded_values {
      query_string = true
      headers      = ["*"]

      cookies {
        forward = "all"
      }
    }
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  viewer_certificate {
    acm_certificate_arn      = var.acm_certificate_arn
    ssl_support_method        = "sni-only"
    minimum_protocol_version  = "TLSv1.2_2021"
  }

  web_acl_id = var.waf_acl_arn

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-websocket-cdn"
    Environment = var.environment
    Project     = var.project_name
  })
}
