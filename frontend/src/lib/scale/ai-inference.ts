export interface AIInferenceConfig {
  modelEndpoint: string
  batchSize: number
  maxRetries: number
  timeoutMs: number
  cacheTTL: number
  fallbackStrategy: 'local' | 'degraded' | 'cache'
}

export const DEFAULT_AI_CONFIG: AIInferenceConfig = {
  modelEndpoint: 'https://ai.7963.app/v1/predict',
  batchSize: 16,
  maxRetries: 2,
  timeoutMs: 5000,
  cacheTTL: 300000,
  fallbackStrategy: 'cache',
}

export function batchInference<T, R>(
  items: T[],
  inferFn: (batch: T[]) => Promise<R[]>,
  batchSize: number = DEFAULT_AI_CONFIG.batchSize
): Promise<R[]> {
  const batches: Promise<R[]>[] = []
  for (let i = 0; i < items.length; i += batchSize) {
    const batch = items.slice(i, i + batchSize)
    batches.push(inferFn(batch))
  }
  return Promise.all(batches).then((results) => results.flat())
}

export function estimateInferenceCost(features: number, modelSize: 'small' | 'medium' | 'large'): number {
  const baseCost = { small: 0.001, medium: 0.005, large: 0.02 }
  return baseCost[modelSize] * features
}

export function shouldRunInferenceLocally(features: number, deviceMemoryGB?: number): boolean {
  const mem = deviceMemoryGB || (navigator as any)?.deviceMemory || 4
  if (mem < 4) return false
  if (mem >= 8 && features < 100) return true
  if (mem >= 16 && features < 1000) return true
  return false
}

export function getPriorityQueue(features: { id: string; priority: number }[]): string[] {
  return [...features]
    .sort((a, b) => b.priority - a.priority)
    .map((f) => f.id)
}

export interface InferenceResult<T> {
  success: boolean
  data?: T
  error?: string
  latencyMs: number
  fromCache: boolean
}

export function createInferenceCache<T>(ttl: number = DEFAULT_AI_CONFIG.cacheTTL) {
  const cache = new Map<string, { data: T; expiry: number }>()

  return {
    get: (key: string): T | null => {
      const entry = cache.get(key)
      if (!entry) return null
      if (Date.now() > entry.expiry) {
        cache.delete(key)
        return null
      }
      return entry.data
    },
    set: (key: string, data: T) => {
      cache.set(key, { data, expiry: Date.now() + ttl })
    },
    clear: () => cache.clear(),
    size: () => cache.size,
  }
}
