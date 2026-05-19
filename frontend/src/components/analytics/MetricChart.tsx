'use client'

import { motion } from 'framer-motion'

interface MetricChartProps {
  data: { date: string; value: number }[]
  label?: string
  color?: string
  height?: number
}

export default function MetricChart({ data, label, color = 'rgba(255,255,255,0.3)', height = 120 }: MetricChartProps) {
  if (data.length === 0) return null

  const max = Math.max(...data.map((d) => d.value), 1)

  return (
    <div>
      {label && <p className="text-xs text-[#8F8F8F] mb-2">{label}</p>}
      <div className="flex items-end gap-0.5" style={{ height }}>
        {data.map((d, i) => {
          const h = (d.value / max) * 100
          return (
            <motion.div
              key={d.date}
              initial={{ height: 0 }}
              animate={{ height: `${Math.max(h, 1)}%` }}
              transition={{ delay: i * 0.02, duration: 0.4 }}
              className="flex-1 rounded-t relative group"
              style={{ backgroundColor: color }}
            >
              <div className="absolute -top-7 left-1/2 -translate-x-1/2 bg-[#EAEAEA] text-black text-[9px] px-1.5 py-0.5 rounded opacity-0 group-hover:opacity-100 whitespace-nowrap transition-opacity pointer-events-none z-10">
                {d.value.toLocaleString()} {d.date && `(${new Date(d.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })})`}
              </div>
            </motion.div>
          )
        })}
      </div>
    </div>
  )
}
