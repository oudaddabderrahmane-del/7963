import apiClient from './client'

export interface StreamingURL {
  url: string
  type: string
  preferred_resolution: string
  variants: { type: string; url: string; width: number; height: number }[]
  thumbnail?: string
}

export interface CDNStats {
  total_media: number
  total_variants: number
  processed: number
  total_size_gb: number
  streaming_levels: string[]
}

export async function getStreamingUrl(
  mediaId: string,
  resolution = '720p'
): Promise<StreamingURL> {
  const { data } = await apiClient.get(`/api/v1/cdn/stream/${mediaId}`, {
    params: { resolution },
  })
  return data.data
}

export async function getThumbnailUrl(
  mediaId: string,
  size: 'small' | 'medium' = 'medium'
): Promise<string> {
  const { data } = await apiClient.get(`/api/v1/cdn/thumbnail/${mediaId}`, {
    params: { size },
  })
  return data.data.url
}

export async function getCDNStats(): Promise<CDNStats> {
  const { data } = await apiClient.get('/api/v1/cdn/stats')
  return data.data
}
