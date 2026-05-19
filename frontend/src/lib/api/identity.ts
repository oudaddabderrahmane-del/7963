import apiClient from './client'

export interface IdentityGraph {
  interests: string[]
  preferred_types: string[]
  skill_level: string
  performance_score: number
  avg_session_minutes: number
  total_watch_minutes: number
  engagement_frequency: string
}

export interface RecommendationResult {
  riders: any[]
  content: any[]
  companies: any[]
  context: any
}

export async function getIdentityGraph(): Promise<IdentityGraph> {
  const { data } = await apiClient.get('/api/v1/identity/graph')
  return data.data
}

export async function trackEvent(
  eventType: string,
  eventCategory: string,
  targetId?: string,
  targetType?: string,
  eventValue = 1.0,
  sessionId?: string,
  metadata?: Record<string, any>
): Promise<void> {
  await apiClient.post('/api/v1/identity/track', {
    event_type: eventType,
    event_category: eventCategory,
    target_id: targetId,
    target_type: targetType,
    event_value: eventValue,
    session_id: sessionId,
    metadata,
  })
}

export async function getPersonalizedRecommendations(topK = 20): Promise<RecommendationResult> {
  const { data } = await apiClient.get('/api/v1/identity/recommendations', {
    params: { top_k: topK },
  })
  return data.data
}

export async function getTalentScoutRecommendations(params?: {
  category?: string
  min_score?: number
  country?: string
}): Promise<{ data: any[] }> {
  const { data } = await apiClient.get('/api/v1/ai/talent-scout', { params })
  return data
}
