interface CacheEntry<T> {
  data: T
  expiry: number
}

const store = new Map<string, CacheEntry<any>>()

const DEFAULT_TTL = 5 * 60 * 1000

export function getCached<T>(key: string): T | null {
  const entry = store.get(key)
  if (!entry) return null
  if (Date.now() > entry.expiry) {
    store.delete(key)
    return null
  }
  return entry.data as T
}

export function setCache<T>(key: string, data: T, ttl: number = DEFAULT_TTL): void {
  store.set(key, { data, expiry: Date.now() + ttl })
}

export function clearCache(pattern?: string): void {
  if (!pattern) {
    store.clear()
    return
  }
  const keys = Array.from(store.keys()).filter(k => k.startsWith(pattern))
  keys.forEach(k => store.delete(k))
}

export async function withCache<T>(
  key: string,
  fetcher: () => Promise<T>,
  ttl: number = DEFAULT_TTL
): Promise<T> {
  const cached = getCached<T>(key)
  if (cached !== null) return cached
  const data = await fetcher()
  setCache(key, data, ttl)
  return data
}

export function getCacheSize(): number {
  return store.size
}
