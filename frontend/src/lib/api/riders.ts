import apiClient from './client'

export interface RiderProfile {
  id: string
  user_id: string
  category: string
  bio?: string
  team?: string
  nationality?: string
  rider_score: number
  consistency_score: number
  speed_score: number
  smoothness_score: number
  precision_score: number
  total_races: number
  wins: number
  podiums: number
  is_available: boolean
}

export async function createRiderProfile(data: {
  category: string
  bio?: string
  team?: string
  nationality?: string
}): Promise<RiderProfile> {
  const { data: res } = await apiClient.post<RiderProfile>('/api/v1/riders/profile', data)
  return res
}

export async function getMyRiderProfile(): Promise<RiderProfile> {
  const { data } = await apiClient.get<RiderProfile>('/api/v1/riders/profile/me')
  return data
}

export async function getRiderProfile(riderId: string): Promise<RiderProfile> {
  const { data } = await apiClient.get<RiderProfile>(`/api/v1/riders/${riderId}`)
  return data
}

export async function searchRiders(params: {
  category?: string
  country?: string
  min_score?: number
  team?: string
  sort_by?: string
  page?: number
  page_size?: number
}): Promise<{ data: RiderProfile[]; page: number; page_size: number }> {
  const { data } = await apiClient.get('/api/v1/riders/search', { params })
  return data
}
