export interface StreamConfig {
  segmentDuration: number
  targetDuration: number
  playlistType: 'vod' | 'event' | 'live'
}

export interface AdaptiveBitrateConfig {
  minBitrate: number
  maxBitrate: number
  startBitrate: number
  bitrateStep: number
  bufferTarget: number
  bufferMin: number
  upswitchWait: number
}

export const DEFAULT_ABR_CONFIG: AdaptiveBitrateConfig = {
  minBitrate: 500,
  maxBitrate: 10000,
  startBitrate: 2500,
  bitrateStep: 500,
  bufferTarget: 30,
  bufferMin: 5,
  upswitchWait: 10,
}

export function computeTargetBuffer(bandwidthKbps: number, bitrateKbps: number): number {
  if (bandwidthKbps <= 0) return DEFAULT_ABR_CONFIG.bufferTarget
  const ratio = bitrateKbps / bandwidthKbps
  if (ratio >= 1.5) return 60
  if (ratio >= 1.0) return 45
  if (ratio >= 0.7) return 30
  return 15
}

export function selectBitrate(
  currentBitrate: number,
  bandwidthKbps: number,
  bufferSeconds: number,
  availableBitrates: number[],
  upswitchCount: number
): number {
  if (availableBitrates.length === 0) return currentBitrate

  const sorted = [...availableBitrates].sort((a, b) => a - b)

  if (bufferSeconds < DEFAULT_ABR_CONFIG.bufferMin) {
    const safe = sorted.filter((b) => b <= bandwidthKbps * 0.6)
    return safe.length > 0 ? safe[safe.length - 1] : sorted[0]
  }

  if (bufferSeconds > DEFAULT_ABR_CONFIG.bufferTarget && upswitchCount >= DEFAULT_ABR_CONFIG.upswitchWait) {
    const upgrade = sorted.filter((b) => b > currentBitrate && b <= bandwidthKbps * 0.8)
    return upgrade.length > 0 ? upgrade[0] : currentBitrate
  }

  if (bufferSeconds < DEFAULT_ABR_CONFIG.bufferTarget) {
    const downgrade = sorted.filter((b) => b < currentBitrate && b <= bandwidthKbps * 0.6)
    return downgrade.length > 0 ? downgrade[downgrade.length - 1] : currentBitrate
  }

  return currentBitrate
}

export function buildHLSPlaylist(segments: { url: string; duration: number }[], config?: Partial<StreamConfig>): string {
  const cfg: StreamConfig = {
    segmentDuration: segments[0]?.duration || 2,
    targetDuration: 6,
    playlistType: 'vod',
    ...config,
  }

  let playlist = '#EXTM3U\n'
  playlist += `#EXT-X-VERSION:3\n`
  playlist += `#EXT-X-TARGETDURATION:${cfg.targetDuration}\n`
  playlist += `#EXT-X-MEDIA-SEQUENCE:0\n`
  playlist += `#EXT-X-PLAYLIST-TYPE:${cfg.playlistType.toUpperCase()}\n\n`

  segments.forEach((seg) => {
    playlist += `#EXTINF:${seg.duration.toFixed(3)},\n`
    playlist += `${seg.url}\n`
  })

  playlist += '#EXT-X-ENDLIST\n'
  return playlist
}

export function getOptimalSegmentCount(durationSeconds: number, segmentDuration: number): number {
  return Math.ceil(durationSeconds / segmentDuration)
}

export const CDN_PROVIDERS = [
  { name: 'CloudFront', regions: ['us-east-1', 'eu-west-1', 'ap-southeast-1'], latencyP95: 45 },
  { name: 'Cloudflare', regions: ['global'], latencyP95: 35 },
  { name: 'Fastly', regions: ['us-east-1', 'eu-west-1'], latencyP95: 40 },
  { name: 'Akamai', regions: ['global'], latencyP95: 30 },
]

export function selectCDN(userRegion: string, providers = CDN_PROVIDERS): string {
  const sorted = [...providers].sort((a, b) => {
    const aHas = a.regions.includes(userRegion) || a.regions.includes('global') ? 0 : 1
    const bHas = b.regions.includes(userRegion) || b.regions.includes('global') ? 0 : 1
    if (aHas !== bHas) return aHas - bHas
    return a.latencyP95 - b.latencyP95
  })
  return sorted[0]?.name || 'Cloudflare'
}
