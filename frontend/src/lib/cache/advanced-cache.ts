interface CacheEntry<T> {
  data: T
  expiry: number
  staleAt: number
  createdAt: number
}

const store = new Map<string, CacheEntry<any>>()

const DEFAULT_TTL = 5 * 60 * 1000
const DEFAULT_STALE_TTL = 30 * 60 * 1000

export const TTL = {
  FEED: 60 * 1000,
  RECOMMENDATIONS: 5 * 60 * 1000,
  LEADERBOARDS: 2 * 60 * 1000,
  VEHICLES: 60 * 60 * 1000,
  COMMENTS: 30 * 1000,
  NOTIFICATIONS: 15 * 1000,
  LIVE_STREAMS: 10 * 1000,
  PROFILES: 5 * 60 * 1000,
  SHORTS: 2 * 60 * 1000,
  ANALYTICS: 5 * 60 * 1000,
} as const

export function getCached<T>(key: string): { data: T; stale: boolean } | null {
  const entry = store.get(key)
  if (!entry) return null
  const now = Date.now()
  if (now > entry.expiry && now > entry.staleAt) {
    store.delete(key)
    return null
  }
  return { data: entry.data as T, stale: now > entry.expiry }
}

export function setCache<T>(
  key: string,
  data: T,
  ttl: number = DEFAULT_TTL,
  staleTtl: number = DEFAULT_STALE_TTL
): void {
  const now = Date.now()
  store.set(key, {
    data,
    expiry: now + ttl,
    staleAt: now + staleTtl,
    createdAt: now,
  })
}

export async function withCache<T>(
  key: string,
  fetcher: () => Promise<T>,
  ttl: number = DEFAULT_TTL,
  staleTtl?: number
): Promise<T> {
  const cached = getCached<T>(key)
  if (cached && !cached.stale) return cached.data
  if (cached && cached.stale) {
    fetcher().then(fresh => {
      setCache(key, fresh, ttl, staleTtl)
    }).catch(() => {})
    return cached.data
  }
  const data = await fetcher()
  setCache(key, data, ttl, staleTtl)
  return data
}

export async function withCacheFresh<T>(
  key: string,
  fetcher: () => Promise<T>,
  ttl: number = DEFAULT_TTL,
  staleTtl?: number
): Promise<T> {
  const data = await fetcher()
  setCache(key, data, ttl, staleTtl)
  return data
}

export function clearCache(pattern?: string): void {
  if (!pattern) {
    store.clear()
    return
  }
  const keys = Array.from(store.keys()).filter(k => k.startsWith(pattern))
  keys.forEach(k => store.delete(k))
}

export function getCacheSize(): number {
  return store.size
}

export function getCacheKeys(): string[] {
  return Array.from(store.keys())
}

export function startBackgroundRefresh(
  key: string,
  fetcher: () => Promise<void>,
  intervalMs: number
): () => void {
  const id = setInterval(async () => {
    try { await fetcher() } catch {}
  }, intervalMs)
  return () => clearInterval(id)
}
