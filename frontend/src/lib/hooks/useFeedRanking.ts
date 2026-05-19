'use client'

import { useState, useEffect, useCallback, useRef } from 'react'
import { rankFeed, computeEngagementScore, computeViralityScore, computeRecencyScore, DEFAULT_WEIGHTS, type FeedItem, type RankingWeights } from '@/lib/scale/feed-ranking'

export function useFeedRanking(
  items: FeedItem[],
  userFollows: string[] = [],
  weights: RankingWeights = DEFAULT_WEIGHTS
) {
  const [ranked, setRanked] = useState<FeedItem[]>([])
  const prevItemsRef = useRef('')

  useEffect(() => {
    const key = items.map((i) => i.id).join(',')
    if (key === prevItemsRef.current && ranked.length > 0) return
    prevItemsRef.current = key

    const result = rankFeed(items, userFollows, weights)
    setRanked(result)
  }, [items, userFollows, weights])

  return ranked
}

export function useFeedInteraction() {
  const queueRef = useRef<{ contentId: string; type: 'view' | 'like' | 'comment' | 'share' }[]>([])
  const timerRef = useRef<ReturnType<typeof setTimeout>>()

  const record = useCallback((contentId: string, type: 'view' | 'like' | 'comment' | 'share') => {
    queueRef.current.push({ contentId, type })

    if (!timerRef.current) {
      timerRef.current = setTimeout(() => {
        const batch = queueRef.current.splice(0)
        timerRef.current = undefined
        if (batch.length === 0) return

        import('@/lib/scale/feed-ranking').then(({ recordInteraction }) => {
          batch.forEach(({ contentId, type }) => {
            recordInteraction(contentId, type).catch(() => {})
          })
        })
      }, 2000)
    }
  }, [])

  useEffect(() => {
    return () => {
      if (timerRef.current) clearTimeout(timerRef.current)
    }
  }, [])

  return { record }
}
