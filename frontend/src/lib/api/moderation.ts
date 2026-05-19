import apiClient from './client'

export interface ModerationResult {
  toxicity_score: number
  spam_score: number
  bot_score: number
  overall_score: number
  action: string
  status: string
}

export interface ModerationQueueItem {
  id: string
  content_id: string
  content_type: string
  moderation_status: string
  ai_score: number
  action: string
  flagged_at: string
}

export async function moderateContent(
  text: string,
  contentId?: string,
  contentType = 'comment'
): Promise<ModerationResult> {
  const { data } = await apiClient.post('/api/v1/moderation/check', {
    text,
    content_id: contentId,
    content_type: contentType,
  })
  return data.data
}

export async function moderateMessage(text: string): Promise<{
  is_blocked: boolean
  toxicity: number
  spam: number
}> {
  const { data } = await apiClient.post('/api/v1/moderation/check/message', {
    text,
  })
  return data.data
}

export async function reportContent(
  targetId: string,
  targetType: string,
  reportType = 'other',
  reason?: string,
  targetUserId?: string
): Promise<{ id: string }> {
  const { data } = await apiClient.post('/api/v1/moderation/report', {
    target_id: targetId,
    target_type: targetType,
    report_type: reportType,
    reason,
    target_user_id: targetUserId,
  })
  return data.data
}

export async function getModerationQueue(
  page = 1
): Promise<{ data: ModerationQueueItem[]; total: number }> {
  const { data } = await apiClient.get('/api/v1/moderation/queue', {
    params: { page, page_size: 20 },
  })
  return data
}
