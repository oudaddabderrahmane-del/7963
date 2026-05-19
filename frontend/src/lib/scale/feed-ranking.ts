import apiClient from '../api/client'

export interface FeedItem {
  id: string
  type: 'video' | 'short' | 'post' | 'live'
  score: number
  freshness: number
  engagement: number
  virality: number
  recency: number
  following_bonus: number
}

export interface RankingWeights {
  freshness: number
  engagement: number
  virality: number
  recency: number
  following: number
  diversity: number
}

export const DEFAULT_WEIGHTS: RankingWeights = {
  freshness: 0.25,
  engagement: 0.3,
  virality: 0.2,
  recency: 0.1,
  following: 0.1,
  diversity: 0.05,
}

export function computeFeedScore(
  item: Partial<FeedItem>,
  userFollows: string[] = [],
  weights: RankingWeights = DEFAULT_WEIGHTS
): number {
  const freshness = Math.max(0, item.freshness || 0) * weights.freshness
  const engagement = Math.max(0, item.engagement || 0) * weights.engagement
  const virality = Math.max(0, item.virality || 0) * weights.virality
  const recency = Math.max(0, item.recency || 0) * weights.recency
  const following = (item.following_bonus || 0) * weights.following

  return freshness + engagement + virality + recency + following
}

export function diversifyFeed(items: FeedItem[], maxPerCreator: number = 2): FeedItem[] {
  const creatorCount = new Map<string, number>()
  return items.filter((item) => {
    const count = creatorCount.get(item.type + item.id) || 0
    if (count >= maxPerCreator) return false
    creatorCount.set(item.type + item.id, count + 1)
    return true
  })
}

export function rankFeed(
  items: FeedItem[],
  userFollows: string[],
  weights: RankingWeights = DEFAULT_WEIGHTS
): FeedItem[] {
  const scored = items.map((item) => ({
    ...item,
    score: computeFeedScore(item, userFollows, weights),
  }))
  scored.sort((a, b) => b.score - a.score)
  return diversifyFeed(scored)
}

export function computeRecencyScore(hoursAgo: number): number {
  return Math.max(0, 1 - hoursAgo / 72)
}

export function computeEngagementScore(likes: number, comments: number, shares: number, views: number): number {
  if (views === 0) return 0
  return (likes * 2 + comments * 3 + shares * 5) / views
}

export function computeViralityScore(shares: number, views: number, timeWindowHours: number): number {
  if (views === 0 || timeWindowHours === 0) return 0
  const shareRate = shares / views
  const velocity = shares / timeWindowHours
  return shareRate * 0.4 + Math.min(velocity / 100, 1) * 0.6
}

export async function fetchRankedFeed(params?: {
  page?: number
  page_size?: number
  type?: string
}): Promise<{ data: FeedItem[]; total: number }> {
  const { data } = await apiClient.get('/api/v1/feed/ranked', { params })
  return data
}

export async function recordInteraction(contentId: string, type: 'view' | 'like' | 'comment' | 'share', metadata?: Record<string, any>): Promise<void> {
  await apiClient.post(`/api/v1/feed/interaction`, { content_id: contentId, type, metadata })
}
