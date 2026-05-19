'use client'

import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { Flag, Check, X, MessageSquare, Video, User, Radio } from 'lucide-react'
import { getReports, resolveReport, dismissReport, type ReportItem } from '@/lib/api/admin'

const TYPE_ICONS: Record<string, typeof Flag> = {
  user: User,
  video: Video,
  comment: MessageSquare,
  live: Radio,
}

export function ModerationQueue() {
  const [reports, setReports] = useState<ReportItem[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)

  const fetchReports = () => {
    setLoading(true)
    getReports({ status: 'pending' })
      .then(data => { setReports(data.reports); setTotal(data.total) })
      .catch(() => {})
      .finally(() => setLoading(false))
  }

  useEffect(() => { fetchReports() }, [])

  const handleResolve = (id: string) => {
    resolveReport(id, 'warn').then(fetchReports)
  }

  const handleDismiss = (id: string) => {
    dismissReport(id).then(fetchReports)
  }

  if (loading) {
    return <div className="text-center py-12 text-[#6F6F6F]">Loading reports...</div>
  }

  if (reports.length === 0) {
    return (
      <div className="text-center py-12">
        <Flag className="w-8 h-8 text-[#6F6F6F] mx-auto mb-3" />
        <p className="text-[#8F8F8F]">No pending reports</p>
      </div>
    )
  }

  return (
    <div className="space-y-3">
      <p className="text-xs text-[#8F8F8F]">{total} pending report{total !== 1 ? 's' : ''}</p>
      {reports.map((report, i) => {
        const Icon = TYPE_ICONS[report.type] || Flag
        return (
          <motion.div
            key={report.id}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.02 }}
            className="p-4 rounded-xl bg-white/[0.03] border border-white/[0.06]"
          >
            <div className="flex items-start justify-between gap-4">
              <div className="flex gap-3 flex-1 min-w-0">
                <div className="w-9 h-9 rounded-lg bg-red-500/10 flex items-center justify-center flex-shrink-0">
                  <Icon className="w-4 h-4 text-red-400" />
                </div>
                <div className="min-w-0">
                  <p className="text-sm text-[#EAEAEA] font-medium truncate">
                    {report.type} report — {report.targetOwner}
                  </p>
                  <p className="text-xs text-[#8F8F8F] mt-0.5 line-clamp-2">{report.reason}</p>
                  <p className="text-[11px] text-[#6F6F6F] mt-1">by {report.reportedBy} · {report.createdAt}</p>
                </div>
              </div>
              <div className="flex items-center gap-2 flex-shrink-0">
                <button
                  onClick={() => handleResolve(report.id)}
                  className="p-2 rounded-lg bg-green-500/10 hover:bg-green-500/20 text-green-400 transition-colors"
                  title="Resolve"
                >
                  <Check className="w-4 h-4" />
                </button>
                <button
                  onClick={() => handleDismiss(report.id)}
                  className="p-2 rounded-lg bg-white/5 hover:bg-white/10 text-[#8F8F8F] transition-colors"
                  title="Dismiss"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            </div>
          </motion.div>
        )
      })}
    </div>
  )
}
