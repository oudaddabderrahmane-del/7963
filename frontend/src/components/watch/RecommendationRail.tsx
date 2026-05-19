'use client'

import { useEffect, useState, useMemo } from 'react'
import Link from 'next/link'
import { getVideoFeed, getTrendingVideos, VideoPost } from '@/lib/api/social'
import { rankVideos, buildUserSignals, WatchEvent, EngagementEvent } from '@/lib/recommendations/engine'

interface RecommendationRailProps {
  currentVideoId: string
  currentUserId?: string
  watchHistory?: WatchEvent[]
  engagements?: EngagementEvent[]
}

export default function RecommendationRail({
  currentVideoId,
  currentUserId,
  watchHistory = [],
  engagements = [],
}: RecommendationRailProps) {
  const [videos, setVideos] = useState<VideoPost[]>([])
  const [loading, setLoading] = useState(true)
  const [mode, setMode] = useState<'ai' | 'related'>('ai')

  useEffect(() => {
    let cancelled = false
    setLoading(true)

    Promise.all([
      getTrendingVideos({ page_size: 20 }).catch(() => ({ data: [] as VideoPost[] })),
      getVideoFeed({ page_size: 20 }).catch(() => ({ data: [] as VideoPost[] })),
    ]).then(([trending, feed]) => {
      if (cancelled) return
      const all = [...(trending.data || []), ...(feed.data || [])]
      const unique = Object.values(
        all.reduce((acc, v) => {
          if (v.id !== currentVideoId) acc[v.id] = v
          return acc
        }, {} as Record<string, VideoPost>)
      )
      setVideos(unique)
      setLoading(false)
    }).catch(() => setLoading(false))

    return () => { cancelled = true }
  }, [currentVideoId])

  const ranked = useMemo(() => {
    if (videos.length === 0) return []
    if (mode === 'ai' && (watchHistory.length > 0 || engagements.length > 0)) {
      const signals = buildUserSignals(watchHistory, engagements)
      return rankVideos(videos, signals, 8)
    }
    return videos.slice(0, 8)
  }, [videos, mode, watchHistory, engagements])

  if (loading) {
    return (
      <div>
        <h3 className="text-sm font-semibold mb-3" style={{ color: '#EAEAEA' }}>Recommended</h3>
        <div className="space-y-3">
          {[1, 2, 3, 4].map(i => (
            <div key={i} className="flex gap-3 animate-pulse">
              <div className="w-40 aspect-video rounded-lg" style={{ backgroundColor: 'rgba(255,255,255,0.04)' }} />
              <div className="flex-1 space-y-2 py-1">
                <div className="h-3 w-full rounded" style={{ backgroundColor: 'rgba(255,255,255,0.05)' }} />
                <div className="h-3 w-16 rounded" style={{ backgroundColor: 'rgba(255,255,255,0.03)' }} />
              </div>
            </div>
          ))}
        </div>
      </div>
    )
  }

  if (ranked.length === 0) {
    return (
      <div>
        <h3 className="text-sm font-semibold mb-3" style={{ color: '#EAEAEA' }}>Recommended</h3>
        <p className="text-xs" style={{ color: '#8F8F8F' }}>No recommendations yet</p>
      </div>
    )
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-sm font-semibold" style={{ color: '#EAEAEA' }}>Recommended</h3>
        {watchHistory.length > 0 && (
          <div className="flex gap-1">
            <button
              onClick={() => setMode('ai')}
              className={`text-[10px] px-2 py-0.5 rounded font-medium transition-all ${
                mode === 'ai' ? 'text-white' : 'text-white/40'
              }`}
              style={{ backgroundColor: mode === 'ai' ? 'rgba(255,255,255,0.08)' : 'transparent' }}
            >
              For You
            </button>
            <button
              onClick={() => setMode('related')}
              className={`text-[10px] px-2 py-0.5 rounded font-medium transition-all ${
                mode === 'related' ? 'text-white' : 'text-white/40'
              }`}
              style={{ backgroundColor: mode === 'related' ? 'rgba(255,255,255,0.08)' : 'transparent' }}
            >
              Related
            </button>
          </div>
        )}
      </div>

      <div className="space-y-3">
        {ranked.map((v) => (
          <Link key={v.id} href={`/watch/${v.id}`}
            className="flex gap-3 p-2 rounded-xl transition-all"
            onMouseEnter={e => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.03)'}
            onMouseLeave={e => e.currentTarget.style.backgroundColor = 'transparent'}
          >
            <div className="w-40 aspect-video rounded-lg shrink-0 flex items-center justify-center relative overflow-hidden"
              style={{ backgroundColor: 'rgba(255,255,255,0.04)' }}
            >
              {v.thumbnail_url ? (
                <img src={v.thumbnail_url} alt="" className="w-full h-full object-cover rounded-lg" loading="lazy" />
              ) : (
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.15)" strokeWidth="1.5">
                  <polygon points="5 3 19 12 5 21 5 3" />
                </svg>
              )}
              {v.duration && (
                <span className="absolute bottom-1 right-1 text-[10px] px-1 py-0.5 rounded font-mono"
                  style={{ backgroundColor: 'rgba(0,0,0,0.8)', color: '#EAEAEA' }}
                >
                  {v.duration}
                </span>
              )}
            </div>
            <div className="min-w-0 flex-1">
              <p className="text-xs font-medium leading-snug line-clamp-2" style={{ color: '#EAEAEA' }}>{v.title || 'Video'}</p>
              <p className="text-[10px] mt-1" style={{ color: '#8F8F8F' }}>{(v.views || 0).toLocaleString()} views</p>
              <p className="text-[10px]" style={{ color: '#8F8F8F' }}>{v.user_id || 'Creator'}</p>
            </div>
          </Link>
        ))}
      </div>
    </div>
  )
}
