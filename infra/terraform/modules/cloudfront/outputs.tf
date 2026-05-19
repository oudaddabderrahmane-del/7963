output "media_cdn_domain" {
  description = "CloudFront media CDN domain name"
  value       = aws_cloudfront_distribution.media.domain_name
}

output "api_cdn_domain" {
  description = "CloudFront API CDN domain name"
  value       = aws_cloudfront_distribution.api.domain_name
}

output "websocket_cdn_domain" {
  description = "CloudFront WebSocket CDN domain name"
  value       = aws_cloudfront_distribution.websocket.domain_name
}

output "distribution_ids" {
  description = "Map of CloudFront distribution IDs"
  value = {
    media     = aws_cloudfront_distribution.media.id
    api       = aws_cloudfront_distribution.api.id
    websocket = aws_cloudfront_distribution.websocket.id
  }
}

output "media_distribution_arn" {
  description = "CloudFront media distribution ARN"
  value       = aws_cloudfront_distribution.media.arn
}

output "api_distribution_arn" {
  description = "CloudFront API distribution ARN"
  value       = aws_cloudfront_distribution.api.arn
}

output "websocket_distribution_arn" {
  description = "CloudFront WebSocket distribution ARN"
  value       = aws_cloudfront_distribution.websocket.arn
}
