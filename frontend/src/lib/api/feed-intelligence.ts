import apiClient from './client'

export interface FeedPost {
  id: string
  user_id: string
  content?: string
  media_urls: string[]
  post_type: string
  like_count: number
  comment_count: number
  share_count: number
  engagement_score: number
  feed_score: number
  is_viral: boolean
  created_at: string
}

export interface FeedResponse {
  data: FeedPost[]
  total: number
  page: number
  page_size: number
}

export async function getFeed(
  feedType: 'trending' | 'latest' | 'following' | 'viral' = 'trending',
  page = 1,
  pageSize = 20
): Promise<FeedResponse> {
  const { data } = await apiClient.get('/api/v1/feed/', {
    params: { feed_type: feedType, page, page_size: pageSize },
  })
  return data
}

export async function recordEngagement(
  contentId: string,
  signalType: string,
  contentType = 'post',
  signalValue = 1.0,
  sessionId?: string
): Promise<void> {
  await apiClient.post('/api/v1/feed/engage', {
    content_id: contentId,
    content_type: contentType,
    signal_type: signalType,
    signal_value: signalValue,
    session_id: sessionId,
  })
}

export async function getTrendingContent(limit = 20): Promise<{ data: any[] }> {
  const { data } = await apiClient.get('/api/v1/feed/trending', { params: { limit } })
  return data
}

export async function getViralTrending(limit = 50): Promise<{ data: any[] }> {
  const { data } = await apiClient.get('/api/v1/feed/virality/trending', { params: { limit } })
  return data
}
