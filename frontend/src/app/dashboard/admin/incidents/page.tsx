'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import apiClient from '@/lib/api/client'

interface Incident {
  id: string
  title: string
  severity: 'critical' | 'warning' | 'info'
  status: 'open' | 'resolved' | 'investigating'
  description: string
  created_at: string
  resolved_at?: string
}

const SEVERITIES = ['All', 'Critical', 'Warning', 'Info']

const SEVERITY_COLORS: Record<string, string> = {
  critical: 'text-red-400 bg-red-400/10 border-red-400/20',
  warning: 'text-yellow-400 bg-yellow-400/10 border-yellow-400/20',
  info: 'text-blue-400 bg-blue-400/10 border-blue-400/20',
}

const STATUS_COLORS: Record<string, string> = {
  open: 'text-red-400',
  investigating: 'text-yellow-400',
  resolved: 'text-green-400',
}

export default function IncidentsPage() {
  const [incidents, setIncidents] = useState<Incident[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [filter, setFilter] = useState('All')

  const fetchIncidents = async () => {
    setLoading(true)
    setError(null)
    try {
      const params: Record<string, string> = {}
      if (filter !== 'All') params.severity = filter.toLowerCase()
      const { data } = await apiClient.get('/api/v1/admin/incidents', { params })
      setIncidents(data.data || [])
    } catch {
      setError('Failed to load incidents')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchIncidents() }, [filter])

  const handleResolve = async (id: string) => {
    try {
      await apiClient.post(`/api/v1/admin/incidents/${id}/resolve`)
      fetchIncidents()
    } catch { /* ignore */ }
  }

  useEffect(() => {
    const interval = setInterval(fetchIncidents, 30000)
    return () => clearInterval(interval)
  }, [filter])

  return (
    <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-semibold text-[#EAEAEA]">Incidents</h1>
        <span className="text-xs text-[#8F8F8F]">Auto-refreshes every 30s</span>
      </div>

      <div className="flex gap-2 mb-6">
        {SEVERITIES.map(s => (
          <button
            key={s}
            onClick={() => setFilter(s)}
            className={`px-4 py-2 rounded-lg text-xs font-semibold uppercase tracking-wider transition-all ${
              filter === s ? 'bg-[#EAEAEA] text-[#090909]' : 'bg-[#111111] border border-white/[0.08] text-[#8F8F8F] hover:text-[#EAEAEA]'
            }`}
          >
            {s}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="space-y-3">
          {[1, 2, 3, 4].map(i => (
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
          <button onClick={fetchIncidents} className="px-5 py-2 text-xs font-semibold uppercase tracking-wider bg-white/[0.06] hover:bg-white/[0.1] border border-white/10 rounded-lg text-[#EAEAEA] transition-all">Retry</button>
        </div>
      ) : incidents.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-20 text-center">
          <span className="text-4xl mb-4">✅</span>
          <p className="text-[#EAEAEA] font-semibold mb-1">No incidents</p>
          <p className="text-[#8F8F8F] text-sm">All systems operating normally</p>
        </div>
      ) : (
        <div className="space-y-3">
          {incidents.map(inc => (
            <div key={inc.id} className="bg-[#111111] border border-white/[0.08] rounded-2xl p-5">
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <span className={`px-2 py-0.5 rounded-md text-[10px] font-semibold uppercase tracking-wider border ${SEVERITY_COLORS[inc.severity]}`}>
                      {inc.severity}
                    </span>
                    <span className={`text-xs font-medium ${STATUS_COLORS[inc.status]}`}>
                      {inc.status}
                    </span>
                  </div>
                  <h3 className="text-sm font-semibold text-[#EAEAEA] mb-1">{inc.title}</h3>
                  <p className="text-xs text-[#8F8F8F] mb-2">{inc.description}</p>
                  <div className="flex items-center gap-4 text-[10px] text-[#8F8F8F]">
                    <span>Created: {new Date(inc.created_at).toLocaleString()}</span>
                    {inc.resolved_at && <span>Resolved: {new Date(inc.resolved_at).toLocaleString()}</span>}
                  </div>
                </div>
                {inc.status !== 'resolved' && (
                  <button
                    onClick={() => handleResolve(inc.id)}
                    className="px-4 py-2 text-xs font-semibold uppercase tracking-wider rounded-lg bg-green-400/10 text-green-400 border border-green-400/20 hover:bg-green-400/20 transition-all shrink-0"
                  >
                    Resolve
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </motion.div>
  )
}
