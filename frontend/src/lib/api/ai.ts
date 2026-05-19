import apiClient from './client'

export interface ModerationResult {
  id: string
  content_id: string
  content_type: 'comment' | 'post' | 'video' | 'stream'
  score: number
  flags: string[]
  action: 'approved' | 'flagged' | 'removed'
  reason?: string
}

export interface SEOSuggestion {
  field: string
  current: string
  suggestion: string
  impact: 'high' | 'medium' | 'low'
  reason: string
}

export interface CoachingTip {
  category: 'content' | 'engagement' | 'growth' | 'technical'
  title: string
  description: string
  impact: number
  action_url?: string
}

export interface ThumbnailScore {
  score: number
  elements: { name: string; score: number; reason: string }[]
  suggestions: string[]
}

export interface SpamResult {
  is_spam: boolean
  confidence: number
  indicators: string[]
}

export interface ScamResult {
  is_scam: boolean
  confidence: number
  risk_level: 'low' | 'medium' | 'high' | 'critical'
  indicators: string[]
}

export interface SponsorshipMatch {
  brand_id: string
  brand_name: string
  relevance_score: number
  audience_overlap: number
  estimated_value: number
  reasons: string[]
}

export interface TalentScore {
  rider_id: string
  name: string
  overall_score: number
  telemetry_score: number
  engagement_score: number
  consistency_score: number
  virality_potential: number
  recommendations: string[]
}

export interface ViralityPrediction {
  score: number
  confidence: number
  estimated_views_7d: number
  estimated_views_30d: number
  peak_hour: number
  factors: { name: string; impact: number }[]
}

// --- Existing API functions (preserved from original) ---

export async function autocomplete(query: string): Promise<string[]> {
  const { data } = await apiClient.get('/api/v1/ai/autocomplete', { params: { q: query } })
  return data.data || []
}

export async function contentOptimize(params: {
  title?: string; description?: string; tags?: string[]; category?: string
}): Promise<{ suggestions: string[]; score: number }> {
  const { data } = await apiClient.post('/api/v1/ai/optimize', params)
  return data.data
}

export async function prepublishScore(params: {
  title?: string; description?: string; category?: string; contentType?: string; tags?: string[]
}): Promise<{ score: number; issues: string[] }> {
  const { data } = await apiClient.post('/api/v1/ai/prepublish-score', params)
  return data.data
}

export async function optimizeTitle(params: { title: string; category?: string }): Promise<{ suggestions: string[]; score: number }> {
  const { data } = await apiClient.post('/api/v1/ai/optimize-title', params)
  return data.data
}

export async function generateThumbnails(prompt?: string, style?: string): Promise<{ options: string[] }> {
  const { data } = await apiClient.post('/api/v1/ai/generate-thumbnails', { prompt, style })
  return data.data || { options: [] }
}

export async function getBestPostTime(): Promise<{ time: string; day: string; confidence: number }> {
  const { data } = await apiClient.get('/api/v1/ai/best-post-time')
  return data.data
}

export async function generateHashtags(params: {
  title?: string; description?: string; category?: string
}): Promise<{ hashtags: string[] }> {
  const { data } = await apiClient.post('/api/v1/ai/generate-hashtags', params)
  return data.data || { hashtags: [] }
}

export async function getCreatorHealth(): Promise<{ score: number; metrics: Record<string, number>; warnings: string[] }> {
  const { data } = await apiClient.get('/api/v1/ai/creator-health')
  return data.data
}

export async function checkDuplication(params: {
  title?: string; description?: string; contentType?: string
}): Promise<{ is_duplicate: boolean; similarity: number; original_id?: string }> {
  const { data } = await apiClient.post('/api/v1/ai/check-duplication', params)
  return data.data
}

export async function checkContentQuality(params: {
  contentType?: string; title?: string; description?: string; fileSize?: number; fileType?: string
}): Promise<{ score: number; feedback: string[] }> {
  const { data } = await apiClient.post('/api/v1/ai/check-quality', params)
  return data.data
}

export async function getDailyMissions(): Promise<{ id: string; title: string; description: string; progress: number; max: number; reward: string }[]> {
  const { data } = await apiClient.get('/api/v1/ai/daily-missions')
  return data.data || []
}

export async function claimMissionReward(missionId: string): Promise<{ claimed: boolean; reward: string }> {
  const { data } = await apiClient.post(`/api/v1/ai/daily-missions/${missionId}/claim`)
  return data.data
}

export async function getCreatorLevel(): Promise<{ level: number; xp: number; xp_to_next: number; title: string }> {
  const { data } = await apiClient.get('/api/v1/ai/creator-level')
  return data.data
}

export async function getStreak(): Promise<{ current: number; longest: number; active: boolean }> {
  const { data } = await apiClient.get('/api/v1/ai/streak')
  return data.data
}

export async function getGrowthCoachInsights(): Promise<{ category: string; tip: string; impact: number }[]> {
  const { data } = await apiClient.get('/api/v1/ai/growth-coach')
  return data.data || []
}

export async function getCreatorGoals(): Promise<{ id: string; title: string; progress: number; target: number; deadline: string }[]> {
  const { data } = await apiClient.get('/api/v1/ai/creator-goals')
  return data.data || []
}

export async function getAchievements(): Promise<{ id: string; title: string; description: string; unlocked: boolean; progress?: number }[]> {
  const { data } = await apiClient.get('/api/v1/ai/achievements')
  return data.data || []
}

export async function suggestCommentReply(comment: string, tone?: string): Promise<string[]> {
  const { data } = await apiClient.post('/api/v1/ai/suggest-reply', { comment, tone: tone || 'friendly' })
  return data.data || []
}

export async function getCreatorHeatmap(): Promise<{ day_of_week: number; hour: number; intensity: number }[]> {
  const { data } = await apiClient.get('/api/v1/ai/creator-heatmap')
  return data.data || []
}

export async function checkRetention(contentId?: string): Promise<{ score: number; drop_off_points: { second: number; retention: number }[]; recommendations: string[] }> {
  const { data } = await apiClient.get(contentId ? `/api/v1/ai/check-retention/${contentId}` : '/api/v1/ai/check-retention')
  return data.data
}

// --- New AI platform functions ---

export async function moderateContent(contentId: string, contentType: string): Promise<ModerationResult> {
  const { data } = await apiClient.post('/api/v1/ai/moderate', { content_id: contentId, content_type: contentType })
  return data.data
}

export async function getSEOSuggestions(contentId: string): Promise<SEOSuggestion[]> {
  const { data } = await apiClient.get(`/api/v1/ai/seo/${contentId}`)
  return data.data
}

export async function getCoachingTips(): Promise<CoachingTip[]> {
  const { data } = await apiClient.get('/api/v1/ai/coach/tips')
  return data.data
}

export async function getCoachingTip(tipId: string): Promise<CoachingTip> {
  const { data } = await apiClient.get(`/api/v1/ai/coach/${tipId}`)
  return data.data
}

export async function scoreThumbnail(imageUrl: string): Promise<ThumbnailScore> {
  const { data } = await apiClient.post('/api/v1/ai/thumbnail-score', { image_url: imageUrl })
  return data.data
}

export async function detectSpam(content: string): Promise<SpamResult> {
  const { data } = await apiClient.post('/api/v1/ai/detect-spam', { content })
  return data.data
}

export async function detectScam(contentId: string): Promise<ScamResult> {
  const { data } = await apiClient.post('/api/v1/ai/detect-scam', { content_id: contentId })
  return data.data
}

export async function matchSponsorships(creatorId: string): Promise<SponsorshipMatch[]> {
  const { data } = await apiClient.get(`/api/v1/ai/sponsorship-match/${creatorId}`)
  return data.data
}

export async function scoutTalent(criteria?: {
  category?: string
  min_telemetry?: number
  min_engagement?: number
}): Promise<TalentScore[]> {
  const { data } = await apiClient.get('/api/v1/ai/talent-scout', { params: criteria })
  return data.data
}

export async function predictVirality(contentId: string): Promise<ViralityPrediction> {
  const { data } = await apiClient.post('/api/v1/ai/predict-virality', { content_id: contentId })
  return data.data
}

export async function batchModerate(params: {
  content_ids: string[]
  content_type: string
}): Promise<ModerationResult[]> {
  const { data } = await apiClient.post('/api/v1/ai/batch-moderate', params)
  return data.data
}
