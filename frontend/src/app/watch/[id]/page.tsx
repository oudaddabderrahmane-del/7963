'use client'

import { useEffect, useState, useCallback } from 'react'
import { useParams } from 'next/navigation'
import Link from 'next/link'
import { getVideo, getVideoFeed, likeVideo, VideoPost } from '@/lib/api/social'
import VideoPlayer from '@/components/watch/VideoPlayer'
import CommentSection from '@/components/watch/CommentSection'
import RecommendationRail from '@/components/watch/RecommendationRail'
import SubscribeButton from '@/components/monetization/SubscribeButton'
import { useMiniPlayerContext } from '@/components/layout/MiniPlayerContext'
import { WatchEvent, EngagementEvent } from '@/lib/recommendations/engine'

export default function WatchPage() {
  const params = useParams()
  const [video, setVideo] = useState<VideoPost | null>(null)
  const [loading, setLoading] = useState(true)
  const [liked, setLiked] = useState(false)
  const [likeCount, setLikeCount] = useState(0)
  const [saved, setSaved] = useState(false)
  const [watchLater, setWatchLater] = useState(false)
  const [descExpanded, setDescExpanded] = useState(false)
  const [watchHistory, setWatchHistory] = useState<WatchEvent[]>([])
  const [engagements, setEngagements] = useState<EngagementEvent[]>([])
  const miniPlayer = useMiniPlayerContext()

  useEffect(() => {
    const stored = localStorage.getItem('watch_history')
    if (stored) {
      try { setWatchHistory(JSON.parse(stored)) } catch {}
    }
    const storedEng = localStorage.getItem('engagement_events')
    if (storedEng) {
      try { setEngagements(JSON.parse(storedEng)) } catch {}
    }
  }, [])

  useEffect(() => {
    if (!params.id) return
    setLoading(true)
    getVideo(params.id as string)
      .then(vid => {
        setVideo(vid)
        setLikeCount(vid.likes || 0)
        const history: WatchEvent[] = JSON.parse(localStorage.getItem('watch_history') || '[]')
        const updated = [...history, { videoId: vid.id, watchDurationSec: 0, timestamp: Date.now() }].slice(-50)
        localStorage.setItem('watch_history', JSON.stringify(updated))
        setWatchHistory(updated)
      })
      .catch(() => setVideo(null))
      .finally(() => setLoading(false))
  }, [params.id])

  const handleTimeUpdate = useCallback((current: number) => {
    if (!video) return
    const history: WatchEvent[] = JSON.parse(localStorage.getItem('watch_history') || '[]')
    const idx = history.findIndex(w => w.videoId === video.id)
    if (idx !== -1 && history[idx].watchDurationSec < current) {
      history[idx].watchDurationSec = Math.round(current)
      localStorage.setItem('watch_history', JSON.stringify(history))
      setWatchHistory([...history])
    }
  }, [video])

  const handleLike = async () => {
    if (!video) return
    try {
      await likeVideo(video.id)
      const newLiked = !liked
      setLiked(newLiked)
      setLikeCount(prev => newLiked ? prev + 1 : prev - 1)
      if (newLiked) {
        const engagement: EngagementEvent = { videoId: video.id, type: 'like', timestamp: Date.now() }
        const stored: EngagementEvent[] = JSON.parse(localStorage.getItem('engagement_events') || '[]')
        const updated = [...stored, engagement].slice(-50)
        localStorage.setItem('engagement_events', JSON.stringify(updated))
        setEngagements(updated)
      }
    } catch {}
  }

  const handleSave = () => {
    if (!video) return
    const savedList: string[] = JSON.parse(localStorage.getItem('saved_videos') || '[]')
    if (saved) {
      const updated = savedList.filter(id => id !== video.id)
      localStorage.setItem('saved_videos', JSON.stringify(updated))
      setSaved(false)
    } else {
      localStorage.setItem('saved_videos', JSON.stringify([...savedList, video.id]))
      setSaved(true)
    }
  }

  const handleWatchLater = () => {
    if (!video) return
    const list: string[] = JSON.parse(localStorage.getItem('watch_later') || '[]')
    if (watchLater) {
      const updated = list.filter(id => id !== video.id)
      localStorage.setItem('watch_later', JSON.stringify(updated))
      setWatchLater(false)
    } else {
      localStorage.setItem('watch_later', JSON.stringify([...list, video.id]))
      setWatchLater(true)
    }
  }

  const handleMiniPlayer = () => {
    if (!video) return
    miniPlayer.open({
      videoId: video.id,
      title: video.title || 'Video',
      thumbnail: video.thumbnail_url,
    })
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center" style={{ backgroundColor: '#090909' }}>
        <div className="w-5 h-5 rounded-full animate-spin" style={{ border: '1px solid rgba(255,255,255,0.1)', borderTopColor: '#EAEAEA' }} />
      </div>
    )
  }

  if (!video) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center gap-3" style={{ backgroundColor: '#090909' }}>
        <p className="text-sm" style={{ color: '#8F8F8F' }}>Video not found</p>
        <Link href="/" className="text-xs transition-colors" style={{ color: '#EAEAEA' }}>Back to home</Link>
      </div>
    )
  }

  return (
    <div className="min-h-screen" style={{ backgroundColor: '#090909' }}>
      <div className="max-w-[1400px] mx-auto px-4 py-6 grid lg:grid-cols-[1fr_360px] gap-6">
        <div>
          <VideoPlayer src={video.video_url} poster={video.thumbnail_url} title={video.title} onTimeUpdate={handleTimeUpdate} />

          <div className="mt-4">
            <h1 className="text-lg font-bold leading-snug" style={{ color: '#EAEAEA' }}>{video.title || 'Untitled'}</h1>

            <div className="flex items-center gap-3 mt-2 text-xs" style={{ color: '#8F8F8F' }}>
              <span>{(video.views || 0).toLocaleString()} views</span>
              {video.created_at && (
                <>
                  <span className="w-1 h-1 rounded-full" style={{ backgroundColor: 'rgba(255,255,255,0.15)' }} />
                  <span>{new Date(video.created_at).toLocaleDateString()}</span>
                </>
              )}
              {video.duration && (
                <>
                  <span className="w-1 h-1 rounded-full" style={{ backgroundColor: 'rgba(255,255,255,0.15)' }} />
                  <span>{video.duration}</span>
                </>
              )}
            </div>

            <div className="flex items-center justify-between mt-4 p-4 rounded-xl" style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}>
              <Link href={`/profile/${video.user_id}`} className="flex items-center gap-3 min-w-0">
                <div className="w-10 h-10 rounded-full flex items-center justify-center text-sm font-bold shrink-0"
                  style={{ backgroundColor: 'rgba(255,255,255,0.06)', color: '#8F8F8F' }}
                >
                  {video.user_id?.charAt(0)?.toUpperCase() || 'U'}
                </div>
                <div className="min-w-0">
                  <p className="text-sm font-medium truncate" style={{ color: '#EAEAEA' }}>{video.user_id || 'Creator'}</p>
                </div>
              </Link>

              <div className="flex items-center gap-2">
                <SubscribeButton tier="rider_pro" variant="outline" />
                <button
                  onClick={handleLike}
                  className="flex items-center gap-1.5 px-4 py-1.5 rounded-lg text-[10px] font-semibold transition-all"
                  style={{ backgroundColor: liked ? 'rgba(255,255,255,0.12)' : 'rgba(255,255,255,0.06)', color: liked ? '#EAEAEA' : '#8F8F8F' }}
                >
                  <svg width="14" height="14" viewBox="0 0 24 24" fill={liked ? '#EAEAEA' : 'none'} stroke="currentColor" strokeWidth="1.5">
                    <path d="M14 9V5a3 3 0 0 0-3-3l-4 9v11h11.28a2 2 0 0 0 2-1.7l1.38-9a2 2 0 0 0-2-2.3zM7 22H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3" />
                  </svg>
                  {likeCount.toLocaleString()}
                </button>

                <button
                  onClick={handleSave}
                  className="p-1.5 rounded-lg transition-all"
                  style={{ color: saved ? '#EAEAEA' : '#8F8F8F' }}
                  title={saved ? 'Remove from saved' : 'Save'}
                >
                  <svg width="16" height="16" viewBox="0 0 24 24" fill={saved ? '#EAEAEA' : 'none'} stroke="currentColor" strokeWidth="1.5">
                    <path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z" />
                  </svg>
                </button>

                <button
                  onClick={handleWatchLater}
                  className="p-1.5 rounded-lg transition-all"
                  style={{ color: watchLater ? '#EAEAEA' : '#8F8F8F' }}
                  title={watchLater ? 'Remove from watch later' : 'Watch later'}
                >
                  <svg width="16" height="16" viewBox="0 0 24 24" fill={watchLater ? '#EAEAEA' : 'none'} stroke="currentColor" strokeWidth="1.5">
                    <circle cx="12" cy="12" r="10" />
                    <polyline points="12 6 12 12 16 14" />
                  </svg>
                </button>
              </div>
            </div>

            {video.description && (
              <div className="mt-3 p-4 rounded-xl cursor-pointer transition-all"
                style={{ backgroundColor: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.06)' }}
                onClick={() => setDescExpanded(!descExpanded)}
              >
                <p className={`text-xs leading-relaxed whitespace-pre-wrap ${descExpanded ? '' : 'line-clamp-3'}`} style={{ color: '#8F8F8F' }}>
                  {video.description}
                </p>
                {video.description.length > 200 && (
                  <span className="text-[10px] font-medium mt-1 inline-block" style={{ color: '#8F8F8F' }}>
                    {descExpanded ? 'Show less' : 'Show more'}
                  </span>
                )}
              </div>
            )}

            <div className="mt-4">
              <button
                onClick={handleMiniPlayer}
                className="flex items-center gap-2 px-3 py-1.5 rounded-lg text-[10px] font-medium transition-all"
                style={{ color: '#8F8F8F', backgroundColor: 'rgba(255,255,255,0.04)' }}
              >
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <rect x="2" y="3" width="20" height="14" rx="2" /><path d="M10 12h11v7H10z" />
                </svg>
                Mini Player
              </button>
            </div>

            <div className="mt-8">
              <CommentSection videoId={video.id} />
            </div>
          </div>
        </div>

        <div>
          <RecommendationRail
            currentVideoId={video.id}
            currentUserId={video.user_id}
            watchHistory={watchHistory}
            engagements={engagements}
          />
        </div>
      </div>
    </div>
  )
}
