'use client'

import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { Users, Video, Eye, DollarSign, TrendingUp, AlertTriangle, Clock, ShieldCheck } from 'lucide-react'
import { getAdminStats, type AdminStats } from '@/lib/api/admin'

const cards = [
  { key: 'totalUsers', label: 'Total Users', icon: Users, suffix: '' },
  { key: 'totalVideos', label: 'Total Videos', icon: Video, suffix: '' },
  { key: 'totalViews', label: 'Total Views', icon: Eye, suffix: '' },
  { key: 'totalRevenue', label: 'Total Revenue', icon: DollarSign, prefix: '$' },
  { key: 'activeUsers24h', label: 'Active (24h)', icon: TrendingUp, suffix: '' },
  { key: 'newUsersToday', label: 'New Today', icon: Users, suffix: '' },
  { key: 'pendingReports', label: 'Pending Reports', icon: AlertTriangle, suffix: '', warn: true },
  { key: 'pendingVerifications', label: 'Verifications', icon: ShieldCheck, suffix: '', warn: true },
]

export function AdminStatsCards() {
  const [stats, setStats] = useState<AdminStats | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let mounted = true
    getAdminStats()
      .then(data => { if (mounted) setStats(data) })
      .catch(() => {})
      .finally(() => { if (mounted) setLoading(false) })
    return () => { mounted = false }
  }, [])

  if (loading) {
    return (
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {cards.map((_, i) => (
          <div key={i} className="h-24 rounded-xl bg-white/[0.03] animate-pulse" />
        ))}
      </div>
    )
  }

  if (!stats) return null

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
      {cards.map((card, i) => {
        const value = stats[card.key as keyof AdminStats] as number
        const Icon = card.icon
        return (
          <motion.div
            key={card.key}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.03 }}
            className={`p-4 rounded-xl border ${
              card.warn && value > 0
                ? 'bg-yellow-500/[0.03] border-yellow-500/10'
                : 'bg-white/[0.03] border-white/[0.06]'
            }`}
          >
            <div className="flex items-center justify-between mb-2">
              <p className="text-xs text-[#8F8F8F]">{card.label}</p>
              <Icon className={`w-4 h-4 ${card.warn ? 'text-yellow-400' : 'text-[#6F6F6F]'}`} />
            </div>
            <p className={`text-2xl font-semibold ${card.warn && value > 0 ? 'text-yellow-400' : 'text-[#EAEAEA]'}`}>
              {card.prefix || ''}{typeof value === 'number' ? value.toLocaleString() : value}{card.suffix}
            </p>
          </motion.div>
        )
      })}
    </div>
  )
}
