'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import { getTopRiders, getActiveStreams } from '@/lib/api/social'

export default function RightSmartPanel() {
  const [riders, setRiders] = useState<any[]>([])
  const [streams, setStreams] = useState<any[]>([])
  const [mounted, setMounted] = useState(false)

  useEffect(() => { setMounted(true) }, [])

  useEffect(() => {
    if (!mounted) return
    getTopRiders({ limit: 5 }).then(r => setRiders(r.data || [])).catch(() => {})
    getActiveStreams({ page_size: 3 }).then(s => setStreams(s.data || [])).catch(() => {})
  }, [mounted])

  if (!mounted) return null

  return (
    <aside
      className="hidden xl:block w-[300px] shrink-0 overflow-y-auto"
      style={{
        height: 'calc(100vh - 72px)',
        position: 'sticky',
        top: 72,
        borderLeft: '1px solid rgba(255,255,255,0.06)',
        backgroundColor: '#090909',
      }}
    >
      <div className="p-4 space-y-6">
        {/* Live Now */}
        {streams.length > 0 && (
          <div>
            <div className="flex items-center gap-2 mb-3">
              <span className="w-2 h-2 rounded-full animate-pulse" style={{ backgroundColor: '#EAEAEA' }} />
              <h3 className="text-xs font-semibold uppercase tracking-wider" style={{ color: '#EAEAEA' }}>Live Now</h3>
            </div>
            <div className="space-y-2">
              {streams.map((s, i) => (
                <Link key={s.id || i} href={`/streaming/${s.id || s.stream_id}`}
                  className="flex items-center gap-3 p-2 rounded-xl transition-all"
                  style={{ backgroundColor: 'rgba(255,255,255,0.02)' }}
                  onMouseEnter={e => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.04)'}
                  onMouseLeave={e => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.02)'}
                >
                  <div className="w-10 h-10 rounded-lg shrink-0 flex items-center justify-center"
                    style={{ backgroundColor: 'rgba(255,255,255,0.04)' }}
                  >
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5">
                      <polygon points="5 3 19 12 5 21 5 3" />
                    </svg>
                  </div>
                  <div className="min-w-0 flex-1">
                    <p className="text-xs font-medium truncate" style={{ color: '#EAEAEA' }}>{s.title || 'Live Stream'}</p>
                    <p className="text-[10px]" style={{ color: '#8F8F8F' }}>{(s.viewer_count || 0).toLocaleString()} viewers</p>
                  </div>
                </Link>
              ))}
            </div>
          </div>
        )}

        {/* Top Riders */}
        {riders.length > 0 && (
          <div>
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-xs font-semibold uppercase tracking-wider" style={{ color: '#EAEAEA' }}>Top Riders</h3>
              <Link href="/leaderboard" className="text-[9px]" style={{ color: '#8F8F8F' }}>View all</Link>
            </div>
            <div className="space-y-1">
              {riders.slice(0, 5).map((r, i) => (
                <Link key={r.id || r.user_id || i} href={`/profiles/${r.id || r.user_id}`}
                  className="flex items-center gap-3 px-2 py-2 rounded-xl transition-all"
                  onMouseEnter={e => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.03)'}
                  onMouseLeave={e => e.currentTarget.style.backgroundColor = 'transparent'}
                >
                  <span className="w-5 text-center text-[9px] font-mono shrink-0" style={{ color: '#8F8F8F' }}>{i + 1}</span>
                  <div className="w-8 h-8 rounded-full shrink-0 flex items-center justify-center text-[10px] font-bold"
                    style={{ backgroundColor: 'rgba(255,255,255,0.04)', color: '#8F8F8F' }}
                  >
                    {(r.profile_image || r.photoURL) ? (
                      <img src={r.profile_image || r.photoURL} alt="" className="w-full h-full object-cover rounded-full" />
                    ) : (r.name?.charAt(0) || r.username?.charAt(0) || 'R')}
                  </div>
                  <div className="min-w-0 flex-1">
                    <p className="text-xs font-medium truncate" style={{ color: '#EAEAEA' }}>{r.name || r.username || `Rider`}</p>
                    {r.rider_score && (
                      <p className="text-[9px]" style={{ color: '#8F8F8F' }}>Score: {r.rider_score}</p>
                    )}
                  </div>
                </Link>
              ))}
            </div>
          </div>
        )}

        {/* Quick Stats */}
        <div className="rounded-2xl p-4" style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}>
          <h3 className="text-xs font-semibold uppercase tracking-wider mb-3" style={{ color: '#EAEAEA' }}>Platform</h3>
          <div className="space-y-2">
            {[
              { label: 'Riders Online', value: '—' },
              { label: 'Active Streams', value: streams.length.toString() },
              { label: 'AI Processing', value: 'Active' },
            ].map(s => (
              <div key={s.label} className="flex items-center justify-between">
                <span className="text-[10px]" style={{ color: '#8F8F8F' }}>{s.label}</span>
                <span className="text-[10px] font-mono" style={{ color: '#EAEAEA' }}>{s.value}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Quick Actions */}
        <div className="space-y-2">
          <Link href="/create"
            className="flex items-center justify-center gap-2 py-2.5 rounded-xl text-xs font-medium transition-all"
            style={{ backgroundColor: '#EAEAEA', color: '#090909' }}
            onMouseEnter={e => e.currentTarget.style.backgroundColor = '#fff'}
            onMouseLeave={e => e.currentTarget.style.backgroundColor = '#EAEAEA'}
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M12 4v16m8-8H4" />
            </svg>
            Create Content
          </Link>
          <Link href="/chat"
            className="flex items-center justify-center gap-2 py-2.5 rounded-xl text-xs font-medium transition-all"
            style={{ color: '#8F8F8F', border: '1px solid rgba(255,255,255,0.08)' }}
            onMouseEnter={e => { e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.04)'; e.currentTarget.style.color = '#EAEAEA' }}
            onMouseLeave={e => { e.currentTarget.style.backgroundColor = 'transparent'; e.currentTarget.style.color = '#8F8F8F' }}
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
            </svg>
            Messages
          </Link>
        </div>
      </div>
    </aside>
  )
}
