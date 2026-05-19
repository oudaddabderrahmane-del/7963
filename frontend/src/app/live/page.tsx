'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import Link from 'next/link'
import { Radio, Users, Play, Plus } from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'
import apiClient from '@/lib/api/client'

interface LiveStreamItem {
  id: string
  title: string
  user_id: string
  viewer_count: number
  thumbnail: string | null
  category: string | null
  started_at: string | null
}

export default function LivePage() {
  const { user } = useAuth()
  const [streams, setStreams] = useState<LiveStreamItem[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchStreams = async () => {
      try {
        const res = await apiClient.get('/api/v1/media/stream/active')
        setStreams(res.data || [])
      } catch {
        setStreams([])
      } finally {
        setLoading(false)
      }
    }
    fetchStreams()
    const interval = setInterval(fetchStreams, 15000)
    return () => clearInterval(interval)
  }, [])

  return (
    <div className="min-h-screen bg-[#090909] pt-24 pb-16">
      <div className="max-w-[1440px] mx-auto px-4 sm:px-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-semibold text-[#EAEAEA]">Live</h1>
            <p className="text-sm text-[#8F8F8F] mt-1">Watch live streams from the 7963 community</p>
          </div>
          {user && (
            <Link
              href="/live/studio"
              className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-red-500/10 text-red-400 text-sm font-medium hover:bg-red-500/20 transition-colors"
            >
              <Radio className="w-4 h-4" />
              Go Live
            </Link>
          )}
        </div>

        {loading ? (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {Array.from({ length: 8 }).map((_, i) => (
              <div key={i} className="aspect-video rounded-xl bg-white/[0.03] animate-pulse" />
            ))}
          </div>
        ) : streams.length === 0 ? (
          <div className="text-center py-20">
            <Radio className="w-12 h-12 text-[#6F6F6F] mx-auto mb-4" />
            <p className="text-[#EAEAEA] font-medium">No live streams right now</p>
            <p className="text-sm text-[#8F8F8F] mt-1">Start one or come back later</p>
            {user && (
              <Link
                href="/live/studio"
                className="inline-flex items-center gap-2 mt-6 px-5 py-2.5 rounded-xl bg-white/10 text-[#EAEAEA] text-sm font-medium hover:bg-white/15 transition-colors"
              >
                <Plus className="w-4 h-4" />
                Go Live
              </Link>
            )}
          </div>
        ) : (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {streams.map((stream, i) => (
              <motion.div
                key={stream.id}
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.03 }}
              >
                <Link href={`/live/${stream.id}`} className="block group">
                  <div className="aspect-video rounded-xl bg-gradient-to-br from-zinc-900 to-black relative overflow-hidden border border-white/[0.06] group-hover:border-white/20 transition-colors">
                    <div className="absolute inset-0 flex items-center justify-center">
                      <Play className="w-10 h-10 text-white/20 group-hover:text-white/40 transition-colors" />
                    </div>
                    <div className="absolute top-3 left-3 flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-red-500/80 backdrop-blur-sm">
                      <span className="w-1.5 h-1.5 rounded-full bg-white animate-pulse" />
                      <span className="text-[10px] font-semibold text-white">LIVE</span>
                    </div>
                    <div className="absolute top-3 right-3 flex items-center gap-1 px-2 py-1 rounded-full bg-black/60 backdrop-blur-sm">
                      <Users className="w-3 h-3 text-white/80" />
                      <span className="text-[10px] text-white/80 font-mono">{stream.viewer_count}</span>
                    </div>
                  </div>
                  <div className="mt-2.5 px-0.5">
                    <p className="text-sm font-medium text-[#EAEAEA] truncate">{stream.title}</p>
                    <p className="text-xs text-[#8F8F8F] mt-0.5">
                      {stream.category || 'Stream'}
                      {stream.started_at && ` · started ${new Date(stream.started_at).toLocaleTimeString()}`}
                    </p>
                  </div>
                </Link>
              </motion.div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
