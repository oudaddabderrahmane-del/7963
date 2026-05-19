'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import apiClient from '@/lib/api/client'

interface AdminStats {
  total_users: number
  active_users: number
  reports: number
  pending_reviews: number
  incidents: number
  system_uptime: string
}

interface Activity {
  id: string
  type: string
  description: string
  timestamp: string
}

interface SystemHealth {
  db: 'healthy' | 'degraded' | 'down'
  redis: 'healthy' | 'degraded' | 'down'
  es: 'healthy' | 'degraded' | 'down'
  storage: 'healthy' | 'degraded' | 'down'
}

function StatCard({ label, value, color }: { label: string; value: string | number; color?: string }) {
  return (
    <div className="bg-[#111111] border border-white/[0.08] rounded-2xl p-5">
      <p className="text-xs text-[#8F8F8F] mb-2">{label}</p>
      <p className={`text-2xl font-bold ${color || 'text-[#EAEAEA]'}`}>{value}</p>
    </div>
  )
}

function HealthBadge({ status }: { status: string }) {
  const colors: Record<string, string> = {
    healthy: 'bg-green-400/10 text-green-400 border-green-400/20',
    degraded: 'bg-yellow-400/10 text-yellow-400 border-yellow-400/20',
    down: 'bg-red-400/10 text-red-400 border-red-400/20',
  }
  return (
    <span className={`px-2 py-0.5 rounded-md text-[10px] font-semibold uppercase tracking-wider border ${colors[status] || colors.healthy}`}>
      {status}
    </span>
  )
}

export default function AdminDashboardPage() {
  const [stats, setStats] = useState<AdminStats | null>(null)
  const [activity, setActivity] = useState<Activity[]>([])
  const [health, setHealth] = useState<SystemHealth | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchData = async () => {
    setLoading(true)
    setError(null)
    try {
      const [statsRes, activityRes, healthRes] = await Promise.all([
        apiClient.get('/api/v1/admin/stats'),
        apiClient.get('/api/v1/admin/activity'),
        apiClient.get('/api/v1/admin/health'),
      ])
      setStats(statsRes.data.data || statsRes.data)
      setActivity(activityRes.data.data || activityRes.data || [])
      setHealth(healthRes.data.data || healthRes.data)
    } catch {
      setError('Failed to load admin data')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchData() }, [])

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {[1, 2, 3, 4, 5, 6].map(i => (
            <div key={i} className="bg-[#111111] border border-white/[0.08] rounded-2xl p-5">
              <div className="animate-pulse">
                <div className="h-3 w-24 bg-white/[0.04] rounded mb-3" />
                <div className="h-7 w-16 bg-white/[0.04] rounded" />
              </div>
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
        <button onClick={fetchData} className="px-5 py-2 text-xs font-semibold uppercase tracking-wider bg-white/[0.06] hover:bg-white/[0.1] border border-white/10 rounded-lg text-[#EAEAEA] transition-all">Retry</button>
      </div>
    )
  }

  return (
    <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}>
      <h1 className="text-xl font-semibold text-[#EAEAEA] mb-6">Dashboard Overview</h1>

      {stats && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
          <StatCard label="Total Users" value={stats.total_users?.toLocaleString() || '—'} />
          <StatCard label="Active Users (24h)" value={stats.active_users?.toLocaleString() || '—'} color="text-green-400" />
          <StatCard label="Reports" value={stats.reports || '—'} color="text-yellow-400" />
          <StatCard label="Pending Reviews" value={stats.pending_reviews || '—'} color="text-orange-400" />
          <StatCard label="Incidents" value={stats.incidents || '—'} color="text-red-400" />
          <StatCard label="System Uptime" value={stats.system_uptime || '—'} color="text-cyan-400" />
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <div className="bg-[#111111] border border-white/[0.08] rounded-2xl p-5">
          <h2 className="text-sm font-semibold text-[#EAEAEA] mb-4">Recent Activity</h2>
          {activity.length === 0 ? (
            <p className="text-sm text-[#8F8F8F]">No recent activity</p>
          ) : (
            <div className="space-y-3">
              {activity.slice(0, 8).map(a => (
                <div key={a.id} className="flex items-start gap-3 text-sm">
                  <div className="w-2 h-2 rounded-full bg-[#EAEAEA]/30 mt-1.5 shrink-0" />
                  <div className="flex-1 min-w-0">
                    <p className="text-[#EAEAEA] text-xs">{a.description}</p>
                    <p className="text-[10px] text-[#8F8F8F] mt-0.5">{new Date(a.timestamp).toLocaleString()}</p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="bg-[#111111] border border-white/[0.08] rounded-2xl p-5">
          <h2 className="text-sm font-semibold text-[#EAEAEA] mb-4">System Health</h2>
          {health ? (
            <div className="space-y-4">
              {[
                { label: 'Database', key: 'db' as const },
                { label: 'Redis', key: 'redis' as const },
                { label: 'Elasticsearch', key: 'es' as const },
                { label: 'Storage', key: 'storage' as const },
              ].map(s => (
                <div key={s.key} className="flex items-center justify-between">
                  <span className="text-sm text-[#8F8F8F]">{s.label}</span>
                  <HealthBadge status={health[s.key]} />
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-[#8F8F8F]">Health data unavailable</p>
          )}
        </div>
      </div>

      <div>
        <h2 className="text-sm font-semibold text-[#EAEAEA] mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <a href="/dashboard/admin/moderation" className="bg-[#111111] border border-white/[0.08] rounded-2xl p-5 hover:border-white/20 transition-all text-center">
            <span className="text-2xl block mb-2">🛡️</span>
            <p className="text-sm font-medium text-[#EAEAEA]">Review Flagged Content</p>
          </a>
          <a href="/dashboard/admin/incidents" className="bg-[#111111] border border-white/[0.08] rounded-2xl p-5 hover:border-white/20 transition-all text-center">
            <span className="text-2xl block mb-2">⚠️</span>
            <p className="text-sm font-medium text-[#EAEAEA]">Check Incidents</p>
          </a>
          <a href="/dashboard/admin/analytics" className="bg-[#111111] border border-white/[0.08] rounded-2xl p-5 hover:border-white/20 transition-all text-center">
            <span className="text-2xl block mb-2">📈</span>
            <p className="text-sm font-medium text-[#EAEAEA]">View Analytics</p>
          </a>
        </div>
      </div>
    </motion.div>
  )
}
