'use client'

import { useState, useRef, useCallback, useEffect } from 'react'
import Link from 'next/link'
import { motion, AnimatePresence } from 'framer-motion'
import { getTrendingVideos } from '@/lib/api/social'
import { useSwipe } from '@/lib/hooks/useSwipe'
import LazyImage from '@/components/common/LazyImage'

export default function ShortsPage() {
  const [shorts, setShorts] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [currentIndex, setCurrentIndex] = useState(0)
  const containerRef = useRef<HTMLDivElement>(null)
  const [liked, setLiked] = useState<Set<number>>(new Set())

  useEffect(() => {
    getTrendingVideos({ page_size: 10 })
      .then(res => setShorts(res.data || []))
      .catch(() => setShorts([]))
      .finally(() => setLoading(false))
  }, [])

  const goNext = useCallback(() => {
    if (currentIndex < shorts.length - 1) goTo(currentIndex + 1)
  }, [currentIndex, shorts.length])

  const goPrev = useCallback(() => {
    if (currentIndex > 0) goTo(currentIndex - 1)
  }, [currentIndex])

  const { swipeHandlers } = useSwipe({
    onSwipeUp: goNext,
    onSwipeDown: goPrev,
  })

  const handleScroll = useCallback(() => {
    if (!containerRef.current) return
    const { scrollTop, clientHeight } = containerRef.current
    const index = Math.round(scrollTop / clientHeight)
    if (index !== currentIndex && index >= 0 && index < shorts.length) {
      setCurrentIndex(index)
    }
  }, [currentIndex, shorts.length])

  useEffect(() => {
    const el = containerRef.current
    if (!el) return
    el.addEventListener('scroll', handleScroll, { passive: true })
    return () => el.removeEventListener('scroll', handleScroll)
  }, [handleScroll])

  const goTo = (index: number) => {
    if (!containerRef.current) return
    containerRef.current.scrollTo({ top: index * containerRef.current.clientHeight, behavior: 'smooth' })
    setCurrentIndex(index)
  }

  const toggleLike = (idx: number) => {
    setLiked(prev => {
      const next = new Set(prev)
      if (next.has(idx)) next.delete(idx)
      else next.add(idx)
      return next
    })
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center" style={{ backgroundColor: '#090909' }}>
        <div className="w-5 h-5 rounded-full animate-spin" style={{ border: '1px solid rgba(255,255,255,0.1)', borderTopColor: '#EAEAEA' }} />
      </div>
    )
  }

  if (shorts.length === 0) {
    return (
      <div className="min-h-screen flex items-center justify-center" style={{ backgroundColor: '#090909' }}>
        <div className="text-center">
          <p className="text-sm" style={{ color: '#8F8F8F' }}>No shorts available yet</p>
          <Link href="/create" className="text-xs mt-2 inline-block transition-colors" style={{ color: '#EAEAEA' }}>
            Create the first short
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div className="h-screen overflow-hidden" style={{ backgroundColor: '#090909' }}>
      <div
        ref={containerRef}
        className="h-full overflow-y-scroll snap-y snap-mandatory"
        style={{ scrollbarWidth: 'none' }}
        {...swipeHandlers}
      >
        {shorts.map((short, i) => (
          <div key={short.id || i} className="h-screen snap-start relative flex items-center justify-center">
            <div className="absolute inset-0" style={{ background: 'linear-gradient(180deg, rgba(0,0,0,0.3) 0%, transparent 30%, transparent 70%, rgba(0,0,0,0.3) 100%)' }} />

            <motion.div
              initial={{ scale: 0.95, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              transition={{ duration: 0.2 }}
              className="relative w-full max-w-[400px] h-full max-h-[700px] mx-4 rounded-3xl overflow-hidden"
              style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
            >
              <LazyImage
                src={short.thumbnail_url}
                alt={short.title || 'Short'}
                className="w-full h-full"
                fallback={
                  <div className="w-full h-full flex items-center justify-center" style={{ backgroundColor: 'rgba(255,255,255,0.02)' }}>
                    <span className="text-2xl font-black font-mono" style={{ color: 'rgba(255,255,255,0.05)' }}>{i + 1}</span>
                  </div>
                }
              />

              <div className="absolute inset-x-0 bottom-0 p-5" style={{ background: 'linear-gradient(0deg, rgba(0,0,0,0.85) 0%, transparent 100%)' }}>
                <div className="flex items-center gap-3 mb-2">
                  <div className="w-9 h-9 rounded-full flex items-center justify-center text-xs font-bold shrink-0"
                    style={{ backgroundColor: 'rgba(255,255,255,0.1)', color: '#EAEAEA' }}
                  >
                    {short.user_id?.charAt(0)?.toUpperCase() || 'U'}
                  </div>
                  <div className="min-w-0 flex-1">
                    <p className="text-sm font-semibold truncate" style={{ color: '#EAEAEA' }}>{short.title || 'Short'}</p>
                    <p className="text-[10px]" style={{ color: '#8F8F8F' }}>{short.user_id || 'Creator'}</p>
                  </div>
                </div>
                <div className="flex items-center gap-4 text-xs" style={{ color: '#8F8F8F' }}>
                  <span className="flex items-center gap-1.5">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M20.84 4.61a5.5 5.5 0 00-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 00-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 000-7.78z" />
                    </svg>
                    {(short.likes || 0).toLocaleString()}
                  </span>
                  <span className="flex items-center gap-1.5">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
                    </svg>
                    {(short.comments_count || 0).toLocaleString()}
                  </span>
                  <span className="flex items-center gap-1.5">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <polygon points="5 3 19 12 5 21 5 3" />
                    </svg>
                    {(short.views || 0).toLocaleString()}
                  </span>
                </div>
              </div>

              <div className="absolute right-3 top-1/2 -translate-y-1/2 flex flex-col gap-3">
                <motion.button
                  whileTap={{ scale: 0.85 }}
                  onClick={() => toggleLike(i)}
                  className="w-10 h-10 rounded-full flex items-center justify-center transition-all"
                  style={{ backgroundColor: liked.has(i) ? 'rgba(255,255,255,0.12)' : 'rgba(255,255,255,0.06)', color: liked.has(i) ? '#EAEAEA' : '#8F8F8F' }}
                >
                  <svg width="16" height="16" viewBox="0 0 24 24" fill={liked.has(i) ? '#EAEAEA' : 'none'} stroke="currentColor" strokeWidth="2">
                    <path d="M20.84 4.61a5.5 5.5 0 00-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 00-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 000-7.78z" />
                  </svg>
                </motion.button>
                <motion.button
                  whileTap={{ scale: 0.85 }}
                  className="w-10 h-10 rounded-full flex items-center justify-center transition-all"
                  style={{ backgroundColor: 'rgba(255,255,255,0.06)', color: '#8F8F8F' }}
                >
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
                  </svg>
                </motion.button>
                <motion.button
                  whileTap={{ scale: 0.85 }}
                  className="w-10 h-10 rounded-full flex items-center justify-center transition-all"
                  style={{ backgroundColor: 'rgba(255,255,255,0.06)', color: '#8F8F8F' }}
                >
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <circle cx="18" cy="5" r="3" /><circle cx="6" cy="12" r="3" /><circle cx="18" cy="19" r="3" />
                  </svg>
                </motion.button>
              </div>
            </motion.div>

            <div className="absolute right-4 md:right-8 top-1/2 -translate-y-1/2 flex flex-col gap-2">
              {shorts.map((_, idx) => (
                <button key={idx} onClick={() => goTo(idx)}
                  className="rounded-full transition-all"
                  style={{
                    width: idx === currentIndex ? 20 : 6,
                    height: 6,
                    backgroundColor: idx === currentIndex ? '#EAEAEA' : 'rgba(255,255,255,0.15)',
                  }}
                />
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
