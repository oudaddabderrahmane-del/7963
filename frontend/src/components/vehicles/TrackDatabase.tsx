'use client'

import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { Search, MapPin, Route, ArrowUpDown } from 'lucide-react'
import { listTracks, type TrackData } from '@/lib/api/vehicles'

const TRACK_TYPES = ['all', 'road', 'oval', 'street', 'rally', 'drag', 'ice', 'kart']

export function TrackDatabase() {
  const [tracks, setTracks] = useState<TrackData[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [type, setType] = useState('all')
  const [page, setPage] = useState(1)
  const perPage = 12

  useEffect(() => {
    setLoading(true)
    listTracks({ page, page_size: perPage, search: search || undefined, track_type: type !== 'all' ? type : undefined })
      .then(data => { setTracks(data.data); setTotal(data.total) })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [page, search, type])

  useEffect(() => { setPage(1) }, [search, type])

  const pages = Math.ceil(total / perPage)

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center gap-3">
        <div className="relative flex-1 min-w-[200px] max-w-sm">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-[#6F6F6F]" />
          <input
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search tracks..."
            className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-white/5 border border-white/10 text-sm text-[#EAEAEA] placeholder:text-[#6F6F6F] focus:outline-none focus:border-white/20"
          />
        </div>
        <div className="flex gap-2 overflow-x-auto">
          {TRACK_TYPES.map(t => (
            <button
              key={t}
              onClick={() => setType(t)}
              className={`shrink-0 px-3 py-1.5 rounded-full text-[10px] font-semibold uppercase tracking-wider transition-all ${
                type === t ? 'bg-white/10 border border-white/20 text-[#EAEAEA]' : 'bg-white/5 border border-white/10 text-[#6F6F6F] hover:text-[#EAEAEA]'
              }`}
            >
              {t}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="h-40 rounded-xl bg-white/[0.03] animate-pulse" />
          ))}
        </div>
      ) : tracks.length === 0 ? (
        <div className="text-center py-16">
          <MapPin className="w-8 h-8 text-[#6F6F6F] mx-auto mb-3" />
          <p className="text-[#8F8F8F]">No tracks found</p>
        </div>
      ) : (
        <>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
            {tracks.map((track, i) => (
              <motion.div
                key={track.id}
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.02 }}
                className="p-5 rounded-xl bg-white/[0.03] border border-white/[0.06] hover:bg-white/[0.05] transition-colors"
              >
                <div className="flex items-start justify-between mb-3">
                  <div>
                    <h3 className="text-sm font-semibold text-[#EAEAEA]">{track.name}</h3>
                    <p className="text-xs text-[#8F8F8F] mt-0.5 flex items-center gap-1">
                      <MapPin className="w-3 h-3" />
                      {track.city}, {track.country}
                    </p>
                  </div>
                  {track.track_type && (
                    <span className="text-[10px] px-2 py-0.5 rounded-full bg-white/5 text-[#8F8F8F] font-medium capitalize">
                      {track.track_type}
                    </span>
                  )}
                </div>

                <div className="flex items-center gap-4 text-xs text-[#6F6F6F]">
                  {track.length_km && (
                    <span className="flex items-center gap-1">
                      <Route className="w-3 h-3" />
                      {track.length_km.toFixed(2)} km
                    </span>
                  )}
                  {track.turns && <span>{track.turns} turns</span>}
                  {track.elevation_change && <span>{track.elevation_change}m elevation</span>}
                  {track.difficulty_score && (
                    <span>{'⭐'.repeat(Math.round(track.difficulty_score / 2))}</span>
                  )}
                </div>

                {(track.lap_record || track.record_holder) && (
                  <div className="mt-3 pt-3 border-t border-white/[0.06] text-[11px] text-[#8F8F8F]">
                    {track.lap_record && <span>Lap record: {track.lap_record}</span>}
                    {track.record_holder && <span> by {track.record_holder}</span>}
                  </div>
                )}
              </motion.div>
            ))}
          </div>

          {pages > 1 && (
            <div className="flex items-center justify-center gap-2 mt-8">
              <button onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page <= 1}
                className="px-4 py-2 rounded-lg bg-white/5 border border-white/10 text-[#8F8F8F] disabled:opacity-30 text-sm transition-colors"
              >
                Previous
              </button>
              <span className="text-sm text-[#6F6F6F]">Page {page} of {pages}</span>
              <button onClick={() => setPage(p => Math.min(pages, p + 1))} disabled={page >= pages}
                className="px-4 py-2 rounded-lg bg-white/5 border border-white/10 text-[#8F8F8F] disabled:opacity-30 text-sm transition-colors"
              >
                Next
              </button>
            </div>
          )}
        </>
      )}
    </div>
  )
}
