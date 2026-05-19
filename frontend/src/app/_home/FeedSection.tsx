'use client'

import { memo } from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import { Skeleton } from '@/components/ui/Skeleton'

const FEED_TABS = ['For You', 'Following', 'Trending', 'Motorsport News', 'Nearby']

const FeedCard = memo(function FeedCard({ item, index }: { item: any; index: number }) {
  const type = (item.type || item.content_type || 'post').toLowerCase()
  const isLive = type === 'live' || item.status === 'live'
  const isShort = type === 'short' || type === 'reel'
  const href = isLive ? `/streaming/${item.id || item.stream_id}` :
    isShort ? `/shorts` : `/feed`

  return (
    <motion.a
      href={href}
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.03, duration: 0.3 }}
      className="block overflow-hidden rounded-2xl group transition-all duration-300"
      style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
      onMouseEnter={e => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.15)'; e.currentTarget.style.transform = 'translateY(-2px)' }}
      onMouseLeave={e => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.08)'; e.currentTarget.style.transform = 'translateY(0)' }}
    >
      <div className={`relative ${isShort ? 'aspect-[9/16]' : 'aspect-video'} overflow-hidden`}
        style={{ backgroundColor: 'rgba(255,255,255,0.02)' }}
      >
        {(item.thumbnail_url || item.image_url) ? (
          <img src={item.thumbnail_url || item.image_url} alt="" loading="lazy"
            className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105" />
        ) : item.video_url ? (
          <div className="w-full h-full flex items-center justify-center">
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth="1.5">
              <polygon points="5 3 19 12 5 21 5 3" fill="rgba(255,255,255,0.03)" />
            </svg>
          </div>
        ) : (
          <div className="w-full h-full flex items-center justify-center">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth="1.5">
              <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
            </svg>
          </div>
        )}
        <div className="absolute inset-0" style={{ background: 'linear-gradient(0deg, rgba(0,0,0,0.4) 0%, transparent 50%)' }} />
        <div className="absolute top-2 left-2 flex gap-1.5">
          {isLive && (
            <span className="flex items-center gap-1 px-1.5 py-0.5 rounded text-[8px] font-semibold"
              style={{ backgroundColor: 'rgba(0,0,0,0.7)', color: '#EAEAEA' }}
            >
              <span className="w-1 h-1 rounded-full animate-pulse" style={{ backgroundColor: '#EAEAEA' }} />
              LIVE
            </span>
          )}
          {isShort && (
            <span className="px-1.5 py-0.5 rounded text-[8px] font-semibold"
              style={{ backgroundColor: 'rgba(255,255,255,0.08)', color: '#8F8F8F' }}
            >
              Short
            </span>
          )}
          {item.ai_generated && (
            <span className="px-1.5 py-0.5 rounded text-[8px] font-mono"
              style={{ backgroundColor: 'rgba(255,255,255,0.04)', color: 'rgba(255,255,255,0.3)' }}
            >
              AI
            </span>
          )}
        </div>
        {item.duration && (
          <span className="absolute bottom-2 right-2 px-1.5 py-0.5 rounded text-[8px] font-mono"
            style={{ backgroundColor: 'rgba(0,0,0,0.6)', color: '#8F8F8F' }}
          >
            {item.duration}
          </span>
        )}
      </div>
      <div className="p-3.5">
        <h3 className="text-sm font-semibold truncate" style={{ color: '#EAEAEA' }}>
          {item.title || 'Untitled'}
        </h3>
        <div className="flex items-center gap-2 mt-1">
          <span className="text-[10px]" style={{ color: '#8F8F8F' }}>{item.author?.name || item.user_id || 'Creator'}</span>
          {item.track_tag && (
            <>
              <span className="text-[6px]" style={{ color: 'rgba(255,255,255,0.15)' }}>●</span>
              <span className="text-[9px]" style={{ color: '#8F8F8F' }}>{item.track_tag}</span>
            </>
          )}
        </div>
        <div className="flex items-center justify-between mt-2 text-[9px] font-mono" style={{ color: 'rgba(255,255,255,0.25)' }}>
          <span>{(item.views || 0).toLocaleString()} views</span>
          {item.engagement_rate !== undefined && (
            <span>{(item.engagement_rate * 100).toFixed(1)}% eng.</span>
          )}
        </div>
      </div>
    </motion.a>
  )
})

export default function FeedSection({ items, loading, activeTab, onTabChange }: {
  items: any[]
  loading: boolean
  activeTab: string
  onTabChange: (tab: string) => void
}) {
  return (
    <section id="feed">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-lg font-black tracking-tighter" style={{ color: '#EAEAEA' }}>Feed</h2>
        <span className="flex items-center gap-1.5 text-[9px] font-mono" style={{ color: '#8F8F8F' }}>
          <span className="w-1.5 h-1.5 rounded-full animate-pulse" style={{ backgroundColor: '#8F8F8F' }} />
          AI Curated
        </span>
      </div>

      <div className="flex gap-2 overflow-x-auto pb-4 mb-6" style={{ scrollbarWidth: 'none' }}>
        {FEED_TABS.map(tab => (
          <button key={tab} onClick={() => onTabChange(tab)}
            className="shrink-0 px-4 py-2 rounded-full text-[10px] font-semibold uppercase tracking-wider transition-all whitespace-nowrap"
            style={{
              backgroundColor: activeTab === tab ? '#EAEAEA' : 'rgba(255,255,255,0.04)',
              color: activeTab === tab ? '#090909' : '#8F8F8F',
              border: activeTab === tab ? 'none' : '1px solid rgba(255,255,255,0.08)',
            }}
          >
            {tab}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
          {Array.from({ length: 8 }).map((_, i) => (
            <div key={i} className="rounded-2xl overflow-hidden" style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}>
              <Skeleton className="aspect-video w-full !rounded-none" />
              <div className="p-4 space-y-2"><Skeleton className="h-4 w-3/4" /><Skeleton className="h-3 w-full" /><Skeleton className="h-3 w-1/2" /></div>
            </div>
          ))}
        </div>
      ) : items.length === 0 ? (
        <div className="text-center py-16">
          <p style={{ color: '#8F8F8F' }} className="text-sm">No content yet. Be the first to post!</p>
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
          {items.map((item, i) => (
            <FeedCard key={item.id || item.content_id || i} item={item} index={i} />
          ))}
        </div>
      )}
    </section>
  )
}
