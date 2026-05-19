'use client'

import { motion } from 'framer-motion'

interface StatCardProps {
  label: string
  value: string
  sub?: string
  trend?: { value: number; positive: boolean }
  large?: boolean
  delay?: number
}

export default function StatCard({ label, value, sub, trend, large, delay = 0 }: StatCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay, duration: 0.3 }}
      className="bg-[#111111] border border-white/10 rounded-2xl p-5"
    >
      <div className="flex items-center justify-between mb-1">
        <p className="text-xs text-[#8F8F8F]">{label}</p>
        {trend && (
          <span className={`flex items-center gap-0.5 text-[10px] font-mono ${trend.positive ? 'text-[#EAEAEA]' : 'text-[#8F8F8F]'}`}>
            <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              {trend.positive
                ? <polyline points="18 15 12 9 6 15" />
                : <polyline points="6 9 12 15 18 9" />
              }
            </svg>
            {trend.value.toFixed(1)}%
          </span>
        )}
      </div>
      <p className={`font-bold font-mono mt-0.5 ${large ? 'text-3xl' : 'text-xl'} text-[#EAEAEA]`}>{value}</p>
      {sub && <p className="text-[10px] text-[#8F8F8F]/70 mt-1">{sub}</p>}
    </motion.div>
  )
}
