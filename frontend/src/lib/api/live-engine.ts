import apiClient from './client'

export interface LiveAnalytics {
  stream_id: string
  title: string
  is_live: boolean
  total_views: number
  peak_viewers: number
  active_viewers: number
  duration_minutes: number
  engagement: {
    total_likes: number
    total_comments: number
    total_shares: number
    engagement_rate: number
  }
}

export interface HeatmapPoint {
  minute: number
  activity_count: number
  intensity: number
}

export interface ChatModerationResult {
  is_blocked: boolean
  reason?: string
  sentiment: string
}

export interface TelemetryOverlay {
  speed: number
  rpm: number
  throttle: number
  brake: number
  gear: number
  lateral_g: number
  rider_score: number
  rider_name?: string
}

export async function getLiveAnalytics(streamId: string): Promise<LiveAnalytics> {
  const { data } = await apiClient.get(`/api/v1/live-engine/analytics/${streamId}`)
  return data.data
}

export async function getEngagementHeatmap(streamId: string): Promise<HeatmapPoint[]> {
  const { data } = await apiClient.get(`/api/v1/live-engine/heatmap/${streamId}`)
  return data.data
}

export async function moderateChatMessage(text: string): Promise<ChatModerationResult> {
  const { data } = await apiClient.post('/api/v1/live-engine/moderate', { text })
  return data.data
}

export async function getTelemetryOverlay(streamId: string, riderId: string): Promise<TelemetryOverlay> {
  const { data } = await apiClient.get(`/api/v1/live-engine/telemetry-overlay/${streamId}`, {
    params: { rider_id: riderId },
  })
  return data.data
}
