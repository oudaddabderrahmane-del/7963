import apiClient from './client'

export interface LiveStream {
  id: string
  user_id: string
  title: string
  category: string
  viewer_count: number
  started_at?: string
}

export async function createStream(data: { title: string; description?: string; category?: string }): Promise<{ data: { id: string } }> {
  const { data: res } = await apiClient.post('/api/v1/live/streams', data)
  return res
}

export async function getLiveStreams(category?: string): Promise<{ data: LiveStream[] }> {
  const { data } = await apiClient.get('/api/v1/live/streams/live', { params: { category } })
  return data
}

export async function getStreamAnalytics(streamId: string): Promise<{ data: any }> {
  const { data } = await apiClient.get(`/api/v1/live/streams/${streamId}/analytics`)
  return data
}
