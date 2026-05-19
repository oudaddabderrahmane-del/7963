'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import apiClient from '@/lib/api/client'

interface ModerationItem {
  id: string
  content_id: string
  content_type: string
  moderation_status: string
  ai_score: number
  action: string
  flagged_at: string
  preview?: string
  user_name?: string
}

const CONTENT_TYPES = ['All', 'Videos', 'Comments', 'Users', 'Livestreams']

export default function ModerationPage() {
  const [queue, setQueue] = useState<ModerationItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [filter, setFilter] = useState('All')
  const [expanded, setExpanded] = useState<string | null>(null)
  const [stats, setStats] = useState({ queue_size: 0, today_reviews: 0, auto_mod_rate: 0 })

  const fetchQueue = async () => {
    setLoading(true)
    setError(null)
    try {
      const params: Record<string, string> = {}
      if (filter !== 'All') params.content_type = filter.toLowerCase().replace(/s$/, '')
      const { data } = await apiClient.get('/api/v1/media/moderation/queue', { params })
      setQueue(data.data || [])
      setStats({
        queue_size: data.total || data.data?.length || 0,
        today_reviews: data.today_reviews || 0,
        auto_mod_rate: data.auto_mod_rate || 0,
      })
    } catch {
      setError('Failed to load moderation queue')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchQueue() }, [filter])

  const handleAction = async (itemId: string, action: 'approve' | 'reject' | 'delete' | 'ban') => {
    try {
      await apiClient.post('/api/v1/media/moderation/review', { item_id: itemId, action })
      setQueue(prev => prev.filter(q => q.id !== itemId))
    } catch { /* ignore */ }
  }

  return (
    <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-semibold text-[#EAEAEA]">Moderation Queue</h1>
      </div>

      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="bg-[#111111] border border-white/[0.08] rounded-2xl p-4">
          <p className="text-xs text-[#8F8F8F]">Queue Size</p>
          <p className="text-xl font-bold text-[#EAEAEA]">{stats.queue_size}</p>
        </div>
        <div className="bg-[#111111] border border-white/[0.08] rounded-2xl p-4">
          <p className="text-xs text-[#8F8F8F]">Today&apos;s Reviews</p>
          <p className="text-xl font-bold text-green-400">{stats.today_reviews}</p>
        </div>
        <div className="bg-[#111111] border border-white/[0.08] rounded-2xl p-4">
          <p className="text-xs text-[#8F8F8F]">Auto-Moderation Rate</p>
          <p className="text-xl font-bold text-cyan-400">{stats.auto_mod_rate}%</p>
        </div>
      </div>

      <div className="flex gap-2 mb-6 overflow-x-auto">
        {CONTENT_TYPES.map(ct => (
          <button
            key={ct}
            onClick={() => setFilter(ct)}
            className={`px-4 py-2 rounded-lg text-xs font-semibold uppercase tracking-wider transition-all ${
              filter === ct ? 'bg-[#EAEAEA] text-[#090909]' : 'bg-[#111111] border border-white/[0.08] text-[#8F8F8F] hover:text-[#EAEAEA]'
            }`}
          >
            {ct}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="space-y-3">
          {[1, 2, 3, 4, 5].map(i => (
            <div key={i} className="animate-pulse bg-[#111111] border border-white/[0.08] rounded-2xl p-5">
              <div className="h-4 w-48 bg-white/[0.04] rounded mb-3" />
              <div className="h-3 w-32 bg-white/[0.04] rounded" />
            </div>
          ))}
        </div>
      ) : error ? (
        <div className="flex flex-col items-center justify-center py-20 text-center">
          <div className="w-16 h-16 rounded-full bg-red-400/10 flex items-center justify-center mb-4">
            <svg className="w-8 h-8 text-red-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="12" cy="12" r="10" /><line x1="12" y1="8" x2="12" y2="12" /><line x1="12" y1="16" x2="12.01" y2="16" />
            </svg>
          </div>
          <p className="text-[#8F8F8F] text-sm mb-4">{error}</p>
          <button onClick={fetchQueue} className="px-5 py-2 text-xs font-semibold uppercase tracking-wider bg-white/[0.06] hover:bg-white/[0.1] border border-white/10 rounded-lg text-[#EAEAEA] transition-all">Retry</button>
        </div>
      ) : queue.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-20 text-center">
          <span className="text-4xl mb-4">✅</span>
          <p className="text-[#EAEAEA] font-semibold mb-1">All caught up</p>
          <p className="text-[#8F8F8F] text-sm">No items in the moderation queue</p>
        </div>
      ) : (
        <div className="space-y-3">
          {queue.map(item => (
            <div key={item.id} className="bg-[#111111] border border-white/[0.08] rounded-2xl overflow-hidden">
              <button
                onClick={() => setExpanded(expanded === item.id ? null : item.id)}
                className="w-full p-5 flex items-center justify-between text-left"
              >
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="px-2 py-0.5 rounded-md text-[10px] font-semibold uppercase tracking-wider bg-white/[0.04] text-[#8F8F8F] border border-white/[0.08]">
                      {item.content_type}
                    </span>
                    <span className={`px-2 py-0.5 rounded-md text-[10px] font-semibold uppercase tracking-wider ${
                      item.moderation_status === 'flagged' ? 'bg-yellow-400/10 text-yellow-400 border border-yellow-400/20' :
                      'bg-orange-400/10 text-orange-400 border border-orange-400/20'
                    }`}>
                      {item.moderation_status}
                    </span>
                  </div>
                  <p className="text-sm text-[#EAEAEA] truncate">{item.preview || `Content #${item.content_id.slice(0, 8)}`}</p>
                  <p className="text-xs text-[#8F8F8F] mt-0.5">Score: {(item.ai_score * 100).toFixed(0)}% · {new Date(item.flagged_at).toLocaleString()}</p>
                </div>
                <svg className={`w-4 h-4 text-[#8F8F8F] shrink-0 ml-4 transition-transform ${expanded === item.id ? 'rotate-180' : ''}`} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <polyline points="6 9 12 15 18 9" />
                </svg>
              </button>
              {expanded === item.id && (
                <div className="px-5 pb-5 flex flex-wrap gap-2 border-t border-white/[0.08] pt-4">
                  <button onClick={() => handleAction(item.id, 'approve')} className="px-4 py-2 text-xs font-semibold uppercase tracking-wider rounded-lg bg-green-400/10 text-green-400 border border-green-400/20 hover:bg-green-400/20 transition-all">Approve</button>
                  <button onClick={() => handleAction(item.id, 'reject')} className="px-4 py-2 text-xs font-semibold uppercase tracking-wider rounded-lg bg-yellow-400/10 text-yellow-400 border border-yellow-400/20 hover:bg-yellow-400/20 transition-all">Reject</button>
                  <button onClick={() => handleAction(item.id, 'delete')} className="px-4 py-2 text-xs font-semibold uppercase tracking-wider rounded-lg bg-red-400/10 text-red-400 border border-red-400/20 hover:bg-red-400/20 transition-all">Delete</button>
                  <button onClick={() => handleAction(item.id, 'ban')} className="px-4 py-2 text-xs font-semibold uppercase tracking-wider rounded-lg bg-red-400/10 text-red-400 border border-red-400/20 hover:bg-red-400/20 transition-all">Ban User</button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </motion.div>
  )
}
