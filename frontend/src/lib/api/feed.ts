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
  created_at: string
}

export async function getFeed(params: {
  feed_type?: 'latest' | 'trending' | 'following'
  page?: number
  page_size?: number
}): Promise<{ data: FeedPost[]; total: number; page: number }> {
  const { data } = await apiClient.get('/api/v1/feed/', { params })
  return data
}
