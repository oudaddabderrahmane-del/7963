import { VideoPost } from '@/lib/api/social'

export interface WatchEvent {
  videoId: string
  watchDurationSec: number
  timestamp: number
}

export interface EngagementEvent {
  videoId: string
  type: 'like' | 'comment' | 'share'
  timestamp: number
}

export interface UserSignals {
  watchHistory: WatchEvent[]
  engagements: EngagementEvent[]
  preferredCategories: string[]
  watchedUserIds: Set<string>
}

const WEIGHTS = {
  WATCH_COMPLETION: 3.0,
  WATCH_PARTIAL: 1.0,
  LIKE: 2.5,
  COMMENT: 2.0,
  SHARE: 3.5,
  RECENCY_HOURS: 0.02,
  CATEGORY_MATCH: 1.5,
  CREATOR_MATCH: 1.8,
}

export function scoreVideo(
  video: VideoPost,
  signals: UserSignals
): number {
  let score = 0

  const watched = signals.watchHistory.find(w => w.videoId === video.id)
  if (watched) {
    score -= 5.0
    return score
  }

  const videoAgeHours = (Date.now() - new Date(video.created_at).getTime()) / 3600000
  score -= videoAgeHours * WEIGHTS.RECENCY_HOURS

  const likedByUser = signals.engagements.some(e => e.videoId === video.id && e.type === 'like')
  const commentedByUser = signals.engagements.some(e => e.videoId === video.id && e.type === 'comment')
  const sharedByUser = signals.engagements.some(e => e.videoId === video.id && e.type === 'share')

  if (likedByUser) score += WEIGHTS.LIKE
  if (commentedByUser) score += WEIGHTS.COMMENT
  if (sharedByUser) score += WEIGHTS.SHARE

  const completedWatch = signals.watchHistory.find(
    w => w.videoId === video.id && w.watchDurationSec >= 60
  )
  if (completedWatch) {
    score += WEIGHTS.WATCH_COMPLETION
  }

  if (signals.preferredCategories.length > 0 && video.video_type) {
    const catMatch = signals.preferredCategories.some(
      cat => video.video_type.toLowerCase().includes(cat.toLowerCase())
    )
    if (catMatch) score += WEIGHTS.CATEGORY_MATCH
  }

  if (signals.watchedUserIds.has(video.user_id)) {
    score += WEIGHTS.CREATOR_MATCH
  }

  score += Math.log2((video.views || 0) + 1) * 0.1
  score += Math.log2((video.likes || 0) + 1) * 0.15
  score += Math.log2((video.comments_count || 0) + 1) * 0.2

  return score
}

export function rankVideos(
  videos: VideoPost[],
  signals: UserSignals,
  topK = 10
): VideoPost[] {
  return videos
    .map(v => ({ video: v, score: scoreVideo(v, signals) }))
    .sort((a, b) => b.score - a.score)
    .slice(0, topK)
    .map(item => item.video)
}

export function buildUserSignals(
  watchHistory: WatchEvent[],
  engagements: EngagementEvent[],
  preferredCategories: string[] = [],
  watchedUserIds: string[] = []
): UserSignals {
  return {
    watchHistory,
    engagements,
    preferredCategories,
    watchedUserIds: new Set(watchedUserIds),
  }
}
