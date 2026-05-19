export interface WSClusterConfig {
  nodeId: string
  region: string
  maxConnections: number
  currentConnections: number
  shard: number
  totalShards: number
}

export interface WSMessage {
  type: string
  channel: string
  payload: any
  timestamp: number
  ttl?: number
}

export function createWSMessage(type: string, channel: string, payload: any): WSMessage {
  return { type, channel, payload, timestamp: Date.now() }
}

export function getChannelShard(channel: string, totalShards: number): number {
  let hash = 0
  for (let i = 0; i < channel.length; i++) {
    hash = ((hash << 5) - hash) + channel.charCodeAt(i)
    hash |= 0
  }
  return Math.abs(hash) % totalShards
}

export function getTotalShardEstimate(maxConnections: number, connectionsPerNode: number): number {
  return Math.ceil(maxConnections / connectionsPerNode)
}

export const WS_CHANNELS = {
  NOTIFICATIONS: (userId: string) => `user:${userId}:notifications`,
  CHAT: (chatId: string) => `chat:${chatId}`,
  LIVE: (streamId: string) => `live:${streamId}`,
  ANALYTICS: (userId: string) => `analytics:${userId}`,
  FEED: (userId: string) => `feed:${userId}`,
} as const

export function prepareWSForScale(url: string, shard: number, totalShards: number): string {
  const base = url.replace(/\/$/, '')
  return `${base}/ws?shard=${shard}&total_shards=${totalShards}`
}

export function getOptimalPingInterval(connections: number): number {
  if (connections > 100000) return 45000
  if (connections > 50000) return 30000
  if (connections > 10000) return 20000
  return 15000
}

export function shouldThrottleMessage(message: WSMessage, queueSize: number): boolean {
  if (queueSize > 1000) return true
  if (message.type === 'presence' && queueSize > 100) return true
  if (message.type === 'typing' && queueSize > 50) return true
  return false
}
