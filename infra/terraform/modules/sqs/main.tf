locals {
  name_prefix = "${var.project_name}-${var.environment}"
}

# Media processing queue (FIFO)
resource "aws_sqs_queue" "media_processing_dlq" {
  name                      = "${local.name_prefix}-media-processing-dlq.fifo"
  fifo_queue                = true
  content_based_deduplication = true
  message_retention_seconds = 1209600 # 14 days

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-media-processing-dlq"
    Environment = var.environment
    Project     = var.project_name
  })
}

resource "aws_sqs_queue" "media_processing" {
  name                      = "${local.name_prefix}-media-processing.fifo"
  fifo_queue                = true
  content_based_deduplication = true
  visibility_timeout_seconds = 600
  message_retention_seconds  = 345600 # 4 days
  receive_wait_time_seconds  = 10
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.media_processing_dlq.arn
    maxReceiveCount     = 3
  })

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-media-processing"
    Environment = var.environment
    Project     = var.project_name
  })
}

# AI inference queue (Standard)
resource "aws_sqs_queue" "ai_inference_dlq" {
  name                      = "${local.name_prefix}-ai-inference-dlq"
  message_retention_seconds = 1209600

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-ai-inference-dlq"
    Environment = var.environment
    Project     = var.project_name
  })
}

resource "aws_sqs_queue" "ai_inference" {
  name                      = "${local.name_prefix}-ai-inference"
  visibility_timeout_seconds = 300
  message_retention_seconds  = 345600
  receive_wait_time_seconds  = 10
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.ai_inference_dlq.arn
    maxReceiveCount     = 3
  })

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-ai-inference"
    Environment = var.environment
    Project     = var.project_name
  })
}

# Feed indexer queue (Standard)
resource "aws_sqs_queue" "feed_indexer_dlq" {
  name                      = "${local.name_prefix}-feed-indexer-dlq"
  message_retention_seconds = 1209600

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-feed-indexer-dlq"
    Environment = var.environment
    Project     = var.project_name
  })
}

resource "aws_sqs_queue" "feed_indexer" {
  name                      = "${local.name_prefix}-feed-indexer"
  visibility_timeout_seconds = 120
  message_retention_seconds  = 345600
  receive_wait_time_seconds  = 10
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.feed_indexer_dlq.arn
    maxReceiveCount     = 3
  })

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-feed-indexer"
    Environment = var.environment
    Project     = var.project_name
  })
}

# Monetization events queue (Standard)
resource "aws_sqs_queue" "monetization_events_dlq" {
  name                      = "${local.name_prefix}-monetization-events-dlq"
  message_retention_seconds = 1209600

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-monetization-events-dlq"
    Environment = var.environment
    Project     = var.project_name
  })
}

resource "aws_sqs_queue" "monetization_events" {
  name                      = "${local.name_prefix}-monetization-events"
  visibility_timeout_seconds = 60
  message_retention_seconds  = 345600
  receive_wait_time_seconds  = 5
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.monetization_events_dlq.arn
    maxReceiveCount     = 3
  })

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-monetization-events"
    Environment = var.environment
    Project     = var.project_name
  })
}

# Notification delivery queue (Standard)
resource "aws_sqs_queue" "notification_delivery_dlq" {
  name                      = "${local.name_prefix}-notification-delivery-dlq"
  message_retention_seconds = 1209600

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-notification-delivery-dlq"
    Environment = var.environment
    Project     = var.project_name
  })
}

resource "aws_sqs_queue" "notification_delivery" {
  name                      = "${local.name_prefix}-notification-delivery"
  visibility_timeout_seconds = 120
  message_retention_seconds  = 345600
  receive_wait_time_seconds  = 10
  delay_seconds              = 0
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.notification_delivery_dlq.arn
    maxReceiveCount     = 3
  })

  tags = merge(var.tags, {
    Name        = "${local.name_prefix}-notification-delivery"
    Environment = var.environment
    Project     = var.project_name
  })
}

# Queue policy allowing EKS roles to access queues
data "aws_caller_identity" "current" {}

data "aws_iam_policy_document" "sqs_access" {
  statement {
    effect = "Allow"
    principals {
      type        = "AWS"
      identifiers = ["arn:aws:iam::${data.aws_caller_identity.current.account_id}:root"]
    }
    actions = [
      "sqs:SendMessage",
      "sqs:ReceiveMessage",
      "sqs:DeleteMessage",
      "sqs:GetQueueAttributes",
      "sqs:GetQueueUrl",
    ]
    resources = [
      aws_sqs_queue.media_processing.arn,
      aws_sqs_queue.ai_inference.arn,
      aws_sqs_queue.feed_indexer.arn,
      aws_sqs_queue.monetization_events.arn,
      aws_sqs_queue.notification_delivery.arn,
    ]
    condition {
      test     = "Bool"
      variable = "aws:SecureTransport"
      values   = ["true"]
    }
  }
}
