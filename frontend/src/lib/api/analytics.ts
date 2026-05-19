import apiClient from './client'

export interface AnalyticsOverview {
  dau: number
  mau: number
  watch_time_minutes: number
  total_views: number
  followers: number
  engagement_rate: number
  ctr: number
  retention_rate: number
  viral_score: number
  revenue: number
  videos_count: number
  shorts_count: number
}

export interface DailyMetric {
  date: string
  views: number
  likes: number
  comments: number
  shares: number
  watch_time: number
  followers_gained: number
}

export interface ViewerSegment {
  age_group: string
  percentage: number
  watch_time: number
  count: number
}

export interface GeoMetric {
  country: string
  views: number
  percentage: number
  flag?: string
}

export interface HeatmapEntry {
  day_of_week: number
  hour: number
  views: number
  intensity: number
}

export interface ContentPerformance {
  id: string
  title: string
  type: 'video' | 'short' | 'live'
  views: number
  likes: number
  comments: number
  shares: number
  ctr: number
  avg_watch_seconds: number
  virality_score: number
}

export interface RevenueBreakdown {
  tips: number
  subscriptions: number
  super_chat: number
  gifts: number
  total: number
  daily: { date: string; amount: number }[]
}

export interface AnalyticsSummary {
  overview: AnalyticsOverview
  daily: DailyMetric[]
  segments: ViewerSegment[]
  geo: GeoMetric[]
  heatmap: HeatmapEntry[]
  top_content: ContentPerformance[]
  revenue: RevenueBreakdown
}

export async function getAnalyticsSummary(period: '7d' | '30d' | '90d' | '1y' = '30d'): Promise<AnalyticsSummary> {
  const { data } = await apiClient.get('/api/v1/analytics/summary', { params: { period } })
  return data.data
}

export async function getAnalyticsRealtime(): Promise<{
  active_viewers: number
  views_today: number
  watch_time_today: number
  revenue_today: number
}> {
  const { data } = await apiClient.get('/api/v1/analytics/realtime')
  return data.data
}

export async function getHeatmap(period: '7d' | '30d' = '30d'): Promise<HeatmapEntry[]> {
  const { data } = await apiClient.get('/api/v1/analytics/heatmap', { params: { period } })
  return data.data
}

export async function getContentAnalytics(contentId: string): Promise<ContentPerformance & {
  views_by_hour: { hour: number; views: number }[]
  retention_curve: { second: number; retention: number }[]
}> {
  const { data } = await apiClient.get(`/api/v1/analytics/content/${contentId}`)
  return data.data
}

export async function getDemographics(): Promise<{
  age: ViewerSegment[]
  geo: GeoMetric[]
  devices: { type: string; percentage: number }[]
  languages: { code: string; percentage: number }[]
}> {
  const { data } = await apiClient.get('/api/v1/analytics/demographics')
  return data.data
}
