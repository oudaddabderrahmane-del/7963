import apiClient from './client'

export interface MediaUploadResponse {
  id: string
  file_type: string
  processing_status: string
  thumbnail_url?: string
  file_size_bytes: number
}

export async function uploadFile(file: File): Promise<MediaUploadResponse> {
  const formData = new FormData()
  formData.append('file', file)
  const { data } = await apiClient.post('/api/v1/media/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data.data
}

export async function getMediaInfo(mediaId: string): Promise<any> {
  const { data } = await apiClient.get(`/api/v1/media/${mediaId}`)
  return data.data
}

export async function getMediaUrl(mediaId: string, variant = 'original'): Promise<string> {
  const { data } = await apiClient.get(`/api/v1/media/${mediaId}/url`, { params: { variant } })
  return data.data.url
}
