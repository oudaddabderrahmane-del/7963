'use client'

import { useState } from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import { Skeleton } from '@/components/ui/Skeleton'

const CATEGORIES = ['All', 'Racing', 'GT3', 'Formula', 'Rally', 'Drift', 'Marathon', 'Cycling']

export default function EventsStrip({ events, loading }: {
  events: any[]
  loading: boolean
}) {
  const [filter, setFilter] = useState('All')

  if (loading) return <Skeleton className="h-40 w-full" />
  if (events.length === 0) return null

  const filtered = filter === 'All' ? events : events.filter(e =>
    (e.type || e.category || '').toLowerCase() === filter.toLowerCase()
  )

  return (
    <section>
      <div className="flex items-center justify-between mb-5">
        <div className="flex items-center gap-3">
          <h2 className="text-lg font-black tracking-tighter" style={{ color: '#EAEAEA' }}>Motorsport Events</h2>
          <span className="text-[9px] px-2 py-0.5 rounded-full font-mono"
            style={{ color: '#8F8F8F', backgroundColor: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.06)' }}
          >
            {filtered.length}
          </span>
        </div>
        <Link href="/motorsport" className="text-[10px] transition-colors" style={{ color: '#8F8F8F' }}>
          Event calendar
        </Link>
      </div>

      <div className="flex gap-2 overflow-x-auto pb-3 mb-4" style={{ scrollbarWidth: 'none' }}>
        {CATEGORIES.map(c => (
          <button key={c} onClick={() => setFilter(c)}
            className="shrink-0 px-3 py-1.5 rounded-full text-[9px] font-semibold uppercase tracking-wider transition-all whitespace-nowrap"
            style={{
              backgroundColor: filter === c ? '#EAEAEA' : 'rgba(255,255,255,0.04)',
              color: filter === c ? '#090909' : '#8F8F8F',
              border: filter === c ? 'none' : '1px solid rgba(255,255,255,0.08)',
            }}
          >
            {c}
          </button>
        ))}
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {filtered.slice(0, 6).map((e, i) => {
          const eventDate = e.date ? new Date(e.date) : null
          const isLive = e.status === 'live' || e.status === 'ongoing'
          return (
            <motion.div
              key={e.id || i}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
              className="rounded-2xl p-4 transition-all duration-300 flex items-start gap-4"
              style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
              onMouseEnter={e => e.currentTarget.style.borderColor = 'rgba(255,255,255,0.15)'}
              onMouseLeave={e => e.currentTarget.style.borderColor = 'rgba(255,255,255,0.08)'}
            >
              <div className="w-14 h-14 rounded-xl flex flex-col items-center justify-center shrink-0"
                style={{ backgroundColor: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.06)' }}
              >
                <span className="text-lg font-bold font-mono" style={{ color: '#EAEAEA' }}>
                  {eventDate ? eventDate.getDate() : '--'}
                </span>
                <span className="text-[7px] uppercase" style={{ color: '#8F8F8F' }}>
                  {eventDate ? eventDate.toLocaleString('en', { month: 'short' }) : 'TBD'}
                </span>
              </div>
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-2">
                  <p className="text-xs font-semibold truncate" style={{ color: '#EAEAEA' }}>{e.title || `Event`}</p>
                  {isLive && (
                    <span className="flex items-center gap-1 px-1.5 py-0.5 rounded text-[7px] font-semibold shrink-0"
                      style={{ backgroundColor: 'rgba(0,0,0,0.6)', color: '#EAEAEA' }}
                    >
                      <span className="w-1 h-1 rounded-full animate-pulse" style={{ backgroundColor: '#EAEAEA' }} />
                      LIVE
                    </span>
                  )}
                </div>
                <p className="text-[9px] capitalize mt-0.5" style={{ color: '#8F8F8F' }}>{e.type || e.category || 'Racing'}</p>
                {e.location && (
                  <p className="text-[8px] mt-0.5 truncate flex items-center gap-1" style={{ color: 'rgba(255,255,255,0.25)' }}>
                    <svg width="8" height="8" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="shrink-0">
                      <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z" />
                      <circle cx="12" cy="10" r="3" />
                    </svg>
                    {e.location}
                  </p>
                )}
                {e.participants !== undefined && (
                  <p className="text-[8px] mt-0.5" style={{ color: 'rgba(255,255,255,0.2)' }}>{e.participants} participants</p>
                )}
              </div>
            </motion.div>
          )
        })}
      </div>
    </section>
  )
}
