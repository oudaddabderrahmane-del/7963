'use client'

import { useState, useEffect, useCallback } from 'react'
import { motion } from 'framer-motion'
import { listTracks, type TrackData } from '@/lib/api/vehicles'
import { Skeleton } from '@/components/ui/Skeleton'

const TRACK_TYPES = ['all', 'road', 'oval', 'street', 'rally', 'drag', 'off-road']

export default function TracksPage() {
  const [tracks, setTracks] = useState<TrackData[]>([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [type, setType] = useState('all')
  const [page, setPage] = useState(1)
  const [total, setTotal] = useState(0)

  const fetchTracks = useCallback(async () => {
    setLoading(true)
    try {
      const res = await listTracks({ page, page_size: 20, search: search || undefined, track_type: type !== 'all' ? type : undefined })
      setTracks(res.data)
      setTotal(res.total)
    } catch { /* noop */ }
    finally { setLoading(false) }
  }, [page, search, type])

  useEffect(() => { fetchTracks() }, [fetchTracks])
  useEffect(() => { setPage(1) }, [search, type])

  const pages = Math.ceil(total / 20)

  return (
    <div className="min-h-screen bg-black pt-20 pb-24">
      <div className="grain-overlay" />
      <div className="max-w-[1440px] mx-auto px-4 sm:px-6">
        <div className="mb-8">
          <div className="flex items-center gap-3 mb-1">
            <h1 className="section-title !mb-0">Racing Tracks</h1>
            {total > 0 && <span className="px-2 py-0.5 rounded-full bg-white/[0.06] border border-white/10 text-[9px] text-white/40 font-mono">{total} tracks</span>}
          </div>
          <p className="section-subtitle">Global circuit database — Monza to Laguna Seca</p>
        </div>

        <div className="flex flex-wrap gap-3 items-center mb-8">
          <div className="relative flex-1 min-w-[200px] max-w-sm">
            <input value={search} onChange={e => setSearch(e.target.value)}
              className="w-full px-4 py-2.5 pl-10 rounded-xl bg-white/[0.04] border border-white/10 text-white/70 placeholder-white/20 text-sm focus:outline-none focus:border-white/20"
              placeholder="Search tracks..." />
            <svg className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
            </svg>
          </div>
          <div className="flex gap-2 overflow-x-auto pb-1">
            {TRACK_TYPES.map(t => (
              <button key={t} onClick={() => setType(t)}
                className={`shrink-0 px-3 py-1.5 rounded-full text-[9px] font-semibold uppercase tracking-wider transition-all ${
                  type === t ? 'bg-white/10 border border-white/20 text-white' : 'bg-white/[0.04] border border-white/10 text-white/40'
                }`}
              >{t}</button>
            ))}
          </div>
        </div>

        {loading ? (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {Array.from({ length: 6 }).map((_, i) => <Skeleton key={i} className="h-32" />)}
          </div>
        ) : tracks.length === 0 ? (
          <div className="text-center py-20"><p className="text-white/20 text-sm">No tracks found</p></div>
        ) : (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {tracks.map((t, i) => (
              <motion.div
                key={t.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.03 }}
                className="glass-card group hover:scale-[1.02] transition-all duration-300"
              >
                <div className="h-24 rounded-xl bg-gradient-to-br from-zinc-900 to-black mb-3 relative flex items-center justify-center overflow-hidden border border-white/[0.04]">
                  <svg viewBox="0 0 200 60" className="w-2/3 h-auto opacity-20">
                    <ellipse cx="100" cy="30" rx="80" ry="20" fill="none" stroke="white" strokeWidth="1" />
                    <path d="M20 30 Q30 5 60 10 Q90 15 100 30" fill="none" stroke="white" strokeWidth="1" />
                    <path d="M180 30 Q170 55 140 50 Q110 45 100 30" fill="none" stroke="white" strokeWidth="1" />
                  </svg>
                  <div className="absolute top-2 right-2 px-1.5 py-0.5 rounded bg-white/10 text-[7px] text-white/60 font-semibold">
                    {t.track_type || 'Circuit'}
                  </div>
                </div>
                <h3 className="text-sm font-semibold text-white truncate">{t.name}</h3>
                <div className="flex items-center gap-2 text-[9px] text-white/30 mt-0.5">
                  {t.country && <span>{t.country}</span>}
                  {t.city && <span>· {t.city}</span>}
                </div>
                <div className="grid grid-cols-3 gap-2 mt-3">
                  {t.length_km && (
                    <div className="p-1.5 rounded-lg bg-white/[0.03] text-center">
                      <p className="text-xs font-mono text-white/60">{t.length_km.toFixed(1)}</p>
                      <p className="text-[7px] text-white/20 uppercase">km</p>
                    </div>
                  )}
                  {t.turns && (
                    <div className="p-1.5 rounded-lg bg-white/[0.03] text-center">
                      <p className="text-xs font-mono text-white/60">{t.turns}</p>
                      <p className="text-[7px] text-white/20 uppercase">Turns</p>
                    </div>
                  )}
                  {t.difficulty_score && (
                    <div className="p-1.5 rounded-lg bg-white/[0.03] text-center">
                      <p className="text-xs font-mono text-white/60">{t.difficulty_score}</p>
                      <p className="text-[7px] text-white/20 uppercase">Difficulty</p>
                    </div>
                  )}
                </div>
                {t.lap_record && (
                  <div className="mt-2 pt-2 border-t border-white/5 text-[8px] text-white/25">
                    <span>Record: {t.lap_record}</span>
                    {t.record_holder && <span className="ml-1">· {t.record_holder}</span>}
                  </div>
                )}
              </motion.div>
            ))}
          </div>
        )}

        {pages > 1 && (
          <div className="flex items-center justify-center gap-2 mt-10">
            <button onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}
              className="px-4 py-2 rounded-lg bg-white/[0.04] border border-white/10 text-white/40 hover:text-white text-xs disabled:opacity-30"
            >Previous</button>
            {Array.from({ length: Math.min(pages, 8) }).map((_, i) => {
              const p = Math.max(1, Math.min(pages - 7, page - 4)) + i
              if (p > pages) return null
              return (
                <button key={p} onClick={() => setPage(p)}
                  className={`w-9 h-9 rounded-lg text-xs font-mono transition-all ${page === p ? 'bg-white text-black font-bold' : 'bg-white/[0.04] border border-white/10 text-white/40'}`}
                >{p}</button>
              )
            })}
            <button onClick={() => setPage(p => Math.min(pages, p + 1))} disabled={page === pages}
              className="px-4 py-2 rounded-lg bg-white/[0.04] border border-white/10 text-white/40 hover:text-white text-xs disabled:opacity-30"
            >Next</button>
          </div>
        )}
      </div>
    </div>
  )
}
