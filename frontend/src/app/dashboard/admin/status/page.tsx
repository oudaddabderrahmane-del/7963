'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import apiClient from '@/lib/api/client'

interface ServiceHealth {
  name: string
  status: 'healthy' | 'degraded' | 'down'
  uptime: string
  response_time: string
  last_checked: string
}

interface CacheStats {
  hit_rate: string
  memory_usage: string
  keys: number
}

interface DbPool {
  active: number
  idle: number
  max: number
}

interface QueueLengths {
  moderation: number
  emails: number
  notifications: number
  processing: number
}

interface SystemStatusData {
  services: ServiceHealth[]
  cache: CacheStats
  db: DbPool
  queues: QueueLengths
}

const SERVICE_ICONS: Record<string, string> = {
  auth: '🔐',
  media: '🎬',
  payments: '💳',
  social: '👥',
  ai: '🤖',
  analytics: '📊',
  vehicle: '🚗',
  feed: '📰',
  search: '🔍',
  notification: '🔔',
}

function StatusDot({ status }: { status: string }) {
  const colors: Record<string, string> = {
    healthy: 'bg-green-400 shadow-[0_0_8px_rgba(74,222,128,0.5)]',
    degraded: 'bg-yellow-400 shadow-[0_0_8px_rgba(250,204,21,0.5)]',
    down: 'bg-red-400 shadow-[0_0_8px_rgba(248,113,113,0.5)]',
  }
  return <div className={`w-3 h-3 rounded-full ${colors[status] || colors.healthy}`} />
}

export default function SystemStatusPage() {
  const [data, setData] = useState<SystemStatusData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchStatus = async () => {
    setLoading(true)
    setError(null)
    try {
      const { data: res } = await apiClient.get('/api/v1/admin/status')
      setData(res.data || res)
    } catch {
      setError('Failed to load system status')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchStatus() }, [])

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {[1, 2, 3, 4, 5, 6].map(i => (
            <div key={i} className="animate-pulse bg-[#111111] border border-white/[0.08] rounded-2xl p-5">
              <div className="flex items-center gap-3 mb-3">
                <div className="w-10 h-10 rounded-full bg-white/[0.04]" />
                <div>
                  <div className="h-4 w-24 bg-white/[0.04] rounded mb-2" />
                  <div className="h-3 w-16 bg-white/[0.04] rounded" />
                </div>
              </div>
              <div className="h-3 w-32 bg-white/[0.04] rounded" />
            </div>
          ))}
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <div className="w-16 h-16 rounded-full bg-red-400/10 flex items-center justify-center mb-4">
          <svg className="w-8 h-8 text-red-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="12" cy="12" r="10" /><line x1="12" y1="8" x2="12" y2="12" /><line x1="12" y1="16" x2="12.01" y2="16" />
          </svg>
        </div>
        <p className="text-[#8F8F8F] text-sm mb-4">{error}</p>
        <button onClick={fetchStatus} className="px-5 py-2 text-xs font-semibold uppercase tracking-wider bg-white/[0.06] hover:bg-white/[0.1] border border-white/10 rounded-lg text-[#EAEAEA] transition-all">Retry</button>
      </div>
    )
  }

  return (
    <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}>
      <h1 className="text-xl font-semibold text-[#EAEAEA] mb-6">System Status</h1>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
        {data?.services?.map(service => (
          <div key={service.name} className="bg-[#111111] border border-white/[0.08] rounded-2xl p-5">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 rounded-full bg-white/[0.04] flex items-center justify-center text-lg">
                {SERVICE_ICONS[service.name] || '🔧'}
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <h3 className="text-sm font-semibold text-[#EAEAEA] capitalize">{service.name}</h3>
                  <StatusDot status={service.status} />
                </div>
                <span className={`text-[10px] font-semibold uppercase tracking-wider ${
                  service.status === 'healthy' ? 'text-green-400' :
                  service.status === 'degraded' ? 'text-yellow-400' : 'text-red-400'
                }`}>
                  {service.status}
                </span>
              </div>
            </div>
            <div className="space-y-1 text-xs text-[#8F8F8F]">
              <p>Uptime: {service.uptime}</p>
              <p>Response: {service.response_time}</p>
              <p>Last checked: {new Date(service.last_checked).toLocaleString()}</p>
            </div>
          </div>
        ))}
      </div>

      {data && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {data.cache && (
            <div className="bg-[#111111] border border-white/[0.08] rounded-2xl p-5">
              <h2 className="text-sm font-semibold text-[#EAEAEA] mb-4">Redis Cache</h2>
              <div className="space-y-3">
                <div className="flex justify-between text-sm"><span className="text-[#8F8F8F]">Hit Rate</span><span className="text-[#EAEAEA] font-medium">{data.cache.hit_rate}</span></div>
                <div className="flex justify-between text-sm"><span className="text-[#8F8F8F]">Memory Usage</span><span className="text-[#EAEAEA] font-medium">{data.cache.memory_usage}</span></div>
                <div className="flex justify-between text-sm"><span className="text-[#8F8F8F]">Keys</span><span className="text-[#EAEAEA] font-medium">{data.cache.keys?.toLocaleString()}</span></div>
              </div>
            </div>
          )}
          {data.db && (
            <div className="bg-[#111111] border border-white/[0.08] rounded-2xl p-5">
              <h2 className="text-sm font-semibold text-[#EAEAEA] mb-4">DB Connection Pool</h2>
              <div className="space-y-3">
                <div className="flex justify-between text-sm"><span className="text-[#8F8F8F]">Active</span><span className="text-[#EAEAEA] font-medium">{data.db.active}</span></div>
                <div className="flex justify-between text-sm"><span className="text-[#8F8F8F]">Idle</span><span className="text-[#EAEAEA] font-medium">{data.db.idle}</span></div>
                <div className="flex justify-between text-sm"><span className="text-[#8F8F8F]">Max</span><span className="text-[#EAEAEA] font-medium">{data.db.max}</span></div>
              </div>
            </div>
          )}
          {data.queues && (
            <div className="bg-[#111111] border border-white/[0.08] rounded-2xl p-5">
              <h2 className="text-sm font-semibold text-[#EAEAEA] mb-4">Queue Lengths</h2>
              <div className="space-y-3">
                <div className="flex justify-between text-sm"><span className="text-[#8F8F8F]">Moderation</span><span className="text-[#EAEAEA] font-medium">{data.queues.moderation}</span></div>
                <div className="flex justify-between text-sm"><span className="text-[#8F8F8F]">Emails</span><span className="text-[#EAEAEA] font-medium">{data.queues.emails}</span></div>
                <div className="flex justify-between text-sm"><span className="text-[#8F8F8F]">Notifications</span><span className="text-[#EAEAEA] font-medium">{data.queues.notifications}</span></div>
                <div className="flex justify-between text-sm"><span className="text-[#8F8F8F]">Processing</span><span className="text-[#EAEAEA] font-medium">{data.queues.processing}</span></div>
              </div>
            </div>
          )}
        </div>
      )}
    </motion.div>
  )
}
