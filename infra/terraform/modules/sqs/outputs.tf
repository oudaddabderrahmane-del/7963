output "queue_urls" {
  description = "Map of SQS queue names to URLs"
  value = {
    media_processing     = aws_sqs_queue.media_processing.id
    ai_inference         = aws_sqs_queue.ai_inference.id
    feed_indexer         = aws_sqs_queue.feed_indexer.id
    monetization_events  = aws_sqs_queue.monetization_events.id
    notification_delivery = aws_sqs_queue.notification_delivery.id
  }
}

output "queue_arns" {
  description = "Map of SQS queue names to ARNs"
  value = {
    media_processing     = aws_sqs_queue.media_processing.arn
    ai_inference         = aws_sqs_queue.ai_inference.arn
    feed_indexer         = aws_sqs_queue.feed_indexer.arn
    monetization_events  = aws_sqs_queue.monetization_events.arn
    notification_delivery = aws_sqs_queue.notification_delivery.arn
  }
}

output "dlq_arns" {
  description = "Map of SQS DLQ names to ARNs"
  value = {
    media_processing_dlq     = aws_sqs_queue.media_processing_dlq.arn
    ai_inference_dlq         = aws_sqs_queue.ai_inference_dlq.arn
    feed_indexer_dlq         = aws_sqs_queue.feed_indexer_dlq.arn
    monetization_events_dlq  = aws_sqs_queue.monetization_events_dlq.arn
    notification_delivery_dlq = aws_sqs_queue.notification_delivery_dlq.arn
  }
}
