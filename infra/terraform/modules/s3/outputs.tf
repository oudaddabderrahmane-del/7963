output "media_bucket_id" {
  description = "S3 media bucket ID"
  value       = aws_s3_bucket.media.id
}

output "media_bucket_arn" {
  description = "S3 media bucket ARN"
  value       = aws_s3_bucket.media.arn
}

output "media_bucket_regional_domain_name" {
  description = "S3 media bucket regional domain name"
  value       = aws_s3_bucket.media.bucket_regional_domain_name
}

output "assets_bucket_id" {
  description = "S3 assets bucket ID"
  value       = aws_s3_bucket.assets.id
}

output "assets_bucket_arn" {
  description = "S3 assets bucket ARN"
  value       = aws_s3_bucket.assets.arn
}

output "logs_bucket_id" {
  description = "S3 logs bucket ID"
  value       = aws_s3_bucket.logs.id
}

output "logs_bucket_arn" {
  description = "S3 logs bucket ARN"
  value       = aws_s3_bucket.logs.arn
}
