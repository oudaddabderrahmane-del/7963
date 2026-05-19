export interface MediaCDNConfig {
  origin: string
  edgeRegions: string[]
  cacheTTL: number
  cacheTTLStale: number
  prefetchEnabled: boolean
  compressionEnabled: boolean
  maxSegmentSize: number
}

export const DEFAULT_MEDIA_CONFIG: MediaCDNConfig = {
  origin: 'https://media.7963.app',
  edgeRegions: ['us-east-1', 'eu-west-1', 'ap-southeast-1', 'sa-east-1'],
  cacheTTL: 86400,
  cacheTTLStale: 604800,
  prefetchEnabled: true,
  compressionEnabled: true,
  maxSegmentSize: 10 * 1024 * 1024,
}

export function getCDNUrl(path: string, config?: Partial<MediaCDNConfig>): string {
  const cfg = { ...DEFAULT_MEDIA_CONFIG, ...config }
  const base = cfg.origin.replace(/\/$/, '')
  const cleanPath = path.startsWith('/') ? path : `/${path}`
  return `${base}${cleanPath}`
}

export function getOptimizedThumbnail(
  imageUrl: string,
  width: number,
  height?: number,
  quality = 85
): string {
  const params = new URLSearchParams({
    w: String(width),
    q: String(quality),
    f: 'webp',
  })
  if (height) params.set('h', String(height))
  return `${imageUrl}?${params.toString()}`
}

export function getVideoSegmentUrl(
  videoId: string,
  segment: number,
  quality: string,
  cdnBase?: string
): string {
  const base = cdnBase || DEFAULT_MEDIA_CONFIG.origin
  return `${base}/videos/${videoId}/segments/${quality}/seg-${segment.toString().padStart(5, '0')}.ts`
}

export function getHLSManifestUrl(videoId: string, cdnBase?: string): string {
  const base = cdnBase || DEFAULT_MEDIA_CONFIG.origin
  return `${base}/videos/${videoId}/master.m3u8`
}

export function getThumbnailVariant(
  imageUrl: string,
  variant: 'tiny' | 'small' | 'medium' | 'large' | 'xlarge'
): string {
  const sizes = { tiny: 120, small: 320, medium: 640, large: 1280, xlarge: 1920 }
  return getOptimizedThumbnail(imageUrl, sizes[variant])
}

export function estimateBandwidthTier(downlinkMbps: number): 'low' | 'medium' | 'high' | 'ultra' {
  if (downlinkMbps < 1) return 'low'
  if (downlinkMbps < 5) return 'medium'
  if (downlinkMbps < 25) return 'high'
  return 'ultra'
}

export function getRecommendedBitrate(tier: ReturnType<typeof estimateBandwidthTier>): number {
  const map = { low: 500, medium: 1500, high: 4000, ultra: 8000 }
  return map[tier]
}
