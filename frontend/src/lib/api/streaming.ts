import apiClient from './client'

export interface StreamInfo {
  id: string
  title: string
  hls_url?: string
  dash_url?: string
  thumbnail_url?: string
  duration_seconds?: number
  bitrates?: { label: string; resolution: string; bitrate: number; url: string }[]
  segments?: { sequence: number; url: string; duration: number }[]
}

export interface CDNEndpoint {
  url: string
  provider: string
  latency_ms: number
  bandwidth_kbps: number
}

export async function getStreamInfo(videoId: string): Promise<StreamInfo> {
  const { data } = await apiClient.get(`/api/v1/stream/${videoId}`)
  return data.data
}

export async function getStreamManifest(videoId: string, format: 'hls' | 'dash' = 'hls'): Promise<string> {
  const { data } = await apiClient.get(`/api/v1/stream/${videoId}/manifest`, {
    params: { format },
    responseType: 'text',
  })
  return data
}

export async function getCDNEndpoints(videoId: string): Promise<CDNEndpoint[]> {
  const { data } = await apiClient.get(`/api/v1/stream/${videoId}/cdns`)
  return data.data
}

export async function reportPlaybackProgress(videoId: string, seconds: number): Promise<void> {
  await apiClient.post(`/api/v1/stream/${videoId}/progress`, { seconds })
}

export async function getPlaybackResume(videoId: string): Promise<{ seconds: number; updated_at: string } | null> {
  const { data } = await apiClient.get(`/api/v1/stream/${videoId}/resume`)
  return data.data
}

export async function getSegmentUrl(videoId: string, segment: number, quality?: string): Promise<string> {
  const { data } = await apiClient.get(`/api/v1/stream/${videoId}/segment/${segment}`, {
    params: { quality },
  })
  return data.url
}

export async function optimizeBuffer(videoId: string, bandwidth_kbps: number): Promise<{
  segment_duration: number
  max_bitrate: number
  recommended_bitrate: number
  buffer_seconds: number
}> {
  const { data } = await apiClient.post(`/api/v1/stream/${videoId}/optimize-buffer`, {
    bandwidth_kbps,
  })
  return data.data
}
