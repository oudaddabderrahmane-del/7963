'use client'

import { useState, useEffect, useCallback } from 'react'
import { getVideoComments, commentOnVideo, VideoComment } from '@/lib/api/social'

interface CommentSectionProps {
  videoId: string
}

export default function CommentSection({ videoId }: CommentSectionProps) {
  const [comments, setComments] = useState<VideoComment[]>([])
  const [total, setTotal] = useState(0)
  const [text, setText] = useState('')
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [page, setPage] = useState(1)
  const [hasMore, setHasMore] = useState(false)

  const fetchComments = useCallback(async (p: number) => {
    setLoading(true)
    try {
      const res = await getVideoComments(videoId, p)
      if (p === 1) {
        setComments(res.data || [])
      } else {
        setComments(prev => [...prev, ...(res.data || [])])
      }
      setTotal(res.total || 0)
      setHasMore((res.pages || 1) > p)
    } catch {
      if (p === 1) setComments([])
    } finally {
      setLoading(false)
    }
  }, [videoId])

  useEffect(() => {
    fetchComments(1)
  }, [fetchComments])

  const handleSubmit = async () => {
    const trimmed = text.trim()
    if (!trimmed || submitting) return
    setSubmitting(true)
    try {
      const newComment = await commentOnVideo(videoId, trimmed)
      setComments(prev => [newComment, ...prev])
      setTotal(t => t + 1)
      setText('')
    } catch {
    } finally {
      setSubmitting(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit()
    }
  }

  const loadMore = () => {
    const next = page + 1
    setPage(next)
    fetchComments(next)
  }

  return (
    <div>
      <div className="flex items-center gap-2 mb-4">
        <h3 className="text-sm font-semibold" style={{ color: '#EAEAEA' }}>Comments</h3>
        <span className="text-[11px]" style={{ color: '#8F8F8F' }}>{total}</span>
      </div>

      <div className="flex items-start gap-3 mb-6">
        <div className="w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold shrink-0"
          style={{ backgroundColor: 'rgba(255,255,255,0.06)', color: '#8F8F8F' }}
        >
          Y
        </div>
        <div className="flex-1">
          <input
            value={text}
            onChange={e => setText(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Add a comment..."
            className="w-full text-sm bg-transparent outline-none pb-2 border-b transition-colors"
            style={{ color: '#EAEAEA', borderColor: 'rgba(255,255,255,0.1)' }}
            onFocus={e => e.currentTarget.style.borderColor = 'rgba(255,255,255,0.3)'}
            onBlur={e => e.currentTarget.style.borderColor = 'rgba(255,255,255,0.1)'}
          />
          <div className="flex justify-end mt-2">
            <button
              onClick={handleSubmit}
              disabled={!text.trim() || submitting}
              className="px-4 py-1.5 rounded-lg text-[10px] font-semibold transition-all disabled:opacity-30"
              style={{ backgroundColor: text.trim() ? '#EAEAEA' : 'rgba(255,255,255,0.06)', color: text.trim() ? '#090909' : '#8F8F8F' }}
            >
              {submitting ? 'Posting...' : 'Comment'}
            </button>
          </div>
        </div>
      </div>

      {loading && comments.length === 0 ? (
        <div className="space-y-4">
          {[1, 2, 3].map(i => (
            <div key={i} className="flex gap-3 animate-pulse">
              <div className="w-8 h-8 rounded-full" style={{ backgroundColor: 'rgba(255,255,255,0.05)' }} />
              <div className="flex-1 space-y-2">
                <div className="h-3 w-24 rounded" style={{ backgroundColor: 'rgba(255,255,255,0.05)' }} />
                <div className="h-3 w-full rounded" style={{ backgroundColor: 'rgba(255,255,255,0.03)' }} />
              </div>
            </div>
          ))}
        </div>
      ) : comments.length === 0 ? (
        <div className="text-center py-8">
          <p className="text-xs" style={{ color: '#8F8F8F' }}>No comments yet. Be the first!</p>
        </div>
      ) : (
        <div className="space-y-4">
          {comments.map(c => (
            <div key={c.id} className="flex gap-3">
              <div className="w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold shrink-0"
                style={{ backgroundColor: 'rgba(255,255,255,0.06)', color: '#8F8F8F' }}
              >
                {(c.user_id || 'U').charAt(0).toUpperCase()}
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <span className="text-[11px] font-medium" style={{ color: '#EAEAEA' }}>{c.user_id || 'User'}</span>
                  <span className="text-[10px]" style={{ color: '#8F8F8F' }}>
                    {new Date(c.created_at).toLocaleDateString()}
                  </span>
                </div>
                <p className="text-sm mt-0.5 leading-relaxed" style={{ color: '#8F8F8F' }}>{c.text}</p>
                <div className="flex items-center gap-3 mt-1">
                  <button className="flex items-center gap-1 text-[10px] transition-colors" style={{ color: '#8F8F8F' }}>
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
                      <path d="M14 9V5a3 3 0 0 0-3-3l-4 9v11h11.28a2 2 0 0 0 2-1.7l1.38-9a2 2 0 0 0-2-2.3zM7 22H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3" />
                    </svg>
                    {c.likes || 0}
                  </button>
                </div>
              </div>
            </div>
          ))}
          {hasMore && (
            <button
              onClick={loadMore}
              className="w-full py-2 text-[11px] font-semibold rounded-lg transition-all"
              style={{ color: '#8F8F8F', backgroundColor: 'rgba(255,255,255,0.03)' }}
              onMouseEnter={e => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.06)'}
              onMouseLeave={e => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.03)'}
            >
              Load more
            </button>
          )}
        </div>
      )}
    </div>
  )
}
