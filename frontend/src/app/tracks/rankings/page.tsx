'use client'

import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { getTrackRankings } from '@/lib/api/recommendations'
import { listTracks, type TrackData } from '@/lib/api/vehicles'
import LoadingShimmer from '@/components/common/LoadingShimmer'

const TRACK_TYPES = [
  { value: '', label: 'All Tracks' },
  { value: 'road', label: 'Road Course' },
  { value: 'oval', label: 'Oval' },
  { value: 'street', label: 'Street Circuit' },
  { value: 'drag', label: 'Drag Strip' },
  { value: 'rally', label: 'Rally Stage' },
  { value: 'kart', label: 'Kart Track' },
]

export default function TrackRankingsPage() {
  const [tracks, setTracks] = useState<TrackData[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [trackType, setTrackType] = useState('')
  const [selectedTrack, setSelectedTrack] = useState<string | null>(null)
  const [rankings, setRankings] = useState<{ rank: number; model_name: string; score: number }[]>([])

  useEffect(() => {
    setIsLoading(true)
    listTracks({ track_type: trackType || undefined })
      .then((res) => setTracks(res.data || []))
      .catch(() => {})
      .finally(() => setIsLoading(false))
  }, [trackType])

  useEffect(() => {
    if (!selectedTrack) { setRankings([]); return }
    getTrackRankings({ track_type: trackType || undefined })
      .then((res) => {
        const ranked = (res.data || []).map((r, i) => ({
          rank: i + 1,
          model_name: r.model?.model_name || r.model?.id || `Vehicle #${i + 1}`,
          score: r.score,
        }))
        setRankings(ranked)
      })
      .catch(() => {})
  }, [selectedTrack, trackType])

  return (
    <div className="min-h-screen bg-black">
      <div className="max-w-5xl mx-auto px-4 py-24">
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
          <h1 className="text-3xl font-bold text-[#EAEAEA]">Track Rankings</h1>
          <p className="text-[#8F8F8F] mt-2">Performance leaderboards by track</p>
        </motion.div>

        <div className="flex flex-col sm:flex-row gap-3 mt-8">
          <select
            value={trackType}
            onChange={(e) => { setTrackType(e.target.value); setSelectedTrack(null) }}
            className="px-4 py-3 bg-[#111111] border border-white/10 rounded-xl text-sm text-[#EAEAEA] focus:outline-none focus:border-white/20"
          >
            {TRACK_TYPES.map((t) => (
              <option key={t.value} value={t.value}>{t.label}</option>
            ))}
          </select>

          <select
            value={selectedTrack || ''}
            onChange={(e) => setSelectedTrack(e.target.value || null)}
            className="flex-1 px-4 py-3 bg-[#111111] border border-white/10 rounded-xl text-sm text-[#EAEAEA] focus:outline-none focus:border-white/20"
          >
            <option value="">Select a track</option>
            {tracks.map((t) => (
              <option key={t.id} value={t.id}>{t.name} {t.country ? `(${t.country})` : ''}</option>
            ))}
          </select>
        </div>

        <div className="mt-8">
          {!selectedTrack ? (
            <div className="py-20 text-center">
              <p className="text-sm text-[#8F8F8F]">Select a track to view rankings</p>
            </div>
          ) : rankings.length === 0 ? (
            <div className="py-20 text-center">
              <p className="text-sm text-[#8F8F8F]">No rankings available for this track</p>
            </div>
          ) : (
            <div className="bg-[#111111] border border-white/10 rounded-2xl overflow-hidden">
              <div className="p-4 border-b border-white/5">
                <h2 className="text-sm font-medium text-[#EAEAEA]">
                  {tracks.find((t) => t.id === selectedTrack)?.name || 'Leaderboard'}
                </h2>
              </div>
              <div className="divide-y divide-white/5">
                {rankings.map((entry, i) => (
                  <motion.div
                    key={`${selectedTrack}-${entry.rank}`}
                    initial={{ opacity: 0, x: -10 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: i * 0.04 }}
                    className="flex items-center gap-4 px-6 py-4 hover:bg-white/[0.02] transition-colors"
                  >
                    <span className={`w-8 text-center text-sm font-bold font-mono ${
                      i === 0 ? 'text-[#EAEAEA] text-lg' :
                      i < 3 ? 'text-[#EAEAEA]' :
                      'text-[#8F8F8F]'
                    }`}>
                      #{entry.rank}
                    </span>
                    <div className="flex-1">
                      <p className="text-sm text-[#EAEAEA] font-medium">{entry.model_name}</p>
                    </div>
                    <div className="flex items-center gap-3">
                      <div className="w-24 h-1.5 bg-black rounded-full overflow-hidden">
                        <div
                          className="h-full bg-white/30 rounded-full"
                          style={{ width: `${entry.score}%` }}
                        />
                      </div>
                      <span className="text-xs font-mono text-[#8F8F8F] w-10 text-right">
                        {Math.round(entry.score)}
                      </span>
                    </div>
                  </motion.div>
                ))}
              </div>
            </div>
          )}
        </div>

        {tracks.length > 0 && !selectedTrack && (
          <div className="mt-8">
            <h2 className="text-sm font-medium text-[#EAEAEA] uppercase tracking-wider mb-4">All Tracks</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {tracks.map((track) => (
                <button
                  key={track.id}
                  onClick={() => setSelectedTrack(track.id)}
                  className="bg-[#111111] border border-white/10 rounded-xl p-4 text-left hover:border-white/20 transition-colors"
                >
                  <p className="text-sm font-medium text-[#EAEAEA]">{track.name}</p>
                  <div className="flex items-center gap-3 mt-2 text-[10px] text-[#8F8F8F]">
                    {track.country && <span>{track.country}</span>}
                    {track.length_km && <span>{track.length_km} km</span>}
                    {track.turns && <span>{track.turns} turns</span>}
                  </div>
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
