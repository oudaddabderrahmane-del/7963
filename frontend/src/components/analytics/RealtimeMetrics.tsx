'use client'

import { useEffect, useState } from 'react'
import { useAnalyticsStore } from '@/stores/analyticsStore'

export default function RealtimeMetrics() {
  const { realtime, fetchRealtime } = useAnalyticsStore()
  const [active, setActive] = useState(false)

  useEffect(() => {
    fetchRealtime()
    const interval = setInterval(fetchRealtime, 30000)
    return () => clearInterval(interval)
  }, [fetchRealtime])

  useEffect(() => {
    setActive(true)
    const t = setTimeout(() => setActive(false), 2000)
    return () => clearTimeout(t)
  }, [realtime?.active_viewers])

  return (
    <div className="bg-[#111111] border border-white/10 rounded-2xl px-5 py-3">
      <div className="flex items-center gap-6">
        <div className="flex items-center gap-2">
          <span className={`w-1.5 h-1.5 rounded-full ${realtime ? 'bg-[#EAEAEA]' : 'bg-[#8F8F8F]'} ${active ? 'animate-pulse' : ''}`} />
          <span className="text-xs text-[#8F8F8F]">Live</span>
        </div>
        <div className="flex items-center gap-6 text-xs">
          <div>
            <span className="text-[#8F8F8F]">Viewers </span>
            <span className="text-[#EAEAEA] font-mono font-semibold">{realtime?.active_viewers?.toLocaleString() || '—'}</span>
          </div>
          <div>
            <span className="text-[#8F8F8F]">Views today </span>
            <span className="text-[#EAEAEA] font-mono font-semibold">{realtime?.views_today?.toLocaleString() || '—'}</span>
          </div>
          <div>
            <span className="text-[#8F8F8F]">Watch time </span>
            <span className="text-[#EAEAEA] font-mono font-semibold">
              {realtime?.watch_time_today ? `${(realtime.watch_time_today / 60).toFixed(0)}h` : '—'}
            </span>
          </div>
          <div>
            <span className="text-[#8F8F8F]">Revenue </span>
            <span className="text-[#EAEAEA] font-mono font-semibold">
              {realtime?.revenue_today ? `$${realtime.revenue_today.toFixed(0)}` : '—'}
            </span>
          </div>
        </div>
      </div>
    </div>
  )
}
