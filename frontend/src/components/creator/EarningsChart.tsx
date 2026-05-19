'use client'

import { useEffect, useState } from 'react'
import { useWalletStore } from '@/stores/walletStore'

const PERIODS = [
  { value: '7d', label: '7D' },
  { value: '30d', label: '30D' },
  { value: '90d', label: '90D' },
  { value: '1y', label: '1Y' },
] as const

export default function EarningsChart() {
  const { earningsBreakdown, dailyEarnings, fetchEarnings } = useWalletStore()
  const [period, setPeriod] = useState<'7d' | '30d' | '90d' | '1y'>('30d')

  useEffect(() => { fetchEarnings(period) }, [fetchEarnings, period])

  const total = earningsBreakdown
    ? earningsBreakdown.tips + earningsBreakdown.subscriptions + earningsBreakdown.super_chat + earningsBreakdown.gifts
    : 0

  const breakdownItems = earningsBreakdown
    ? [
        { label: 'Tips', value: earningsBreakdown.tips, pct: total > 0 ? (earningsBreakdown.tips / total) * 100 : 0 },
        { label: 'Subscriptions', value: earningsBreakdown.subscriptions, pct: total > 0 ? (earningsBreakdown.subscriptions / total) * 100 : 0 },
        { label: 'Super Chat', value: earningsBreakdown.super_chat, pct: total > 0 ? (earningsBreakdown.super_chat / total) * 100 : 0 },
        { label: 'Gifts', value: earningsBreakdown.gifts, pct: total > 0 ? (earningsBreakdown.gifts / total) * 100 : 0 },
      ]
    : []

  const maxDaily = dailyEarnings.length > 0
    ? Math.max(...dailyEarnings.map((d) => d.amount), 1)
    : 1

  const formatUSD = (n: number) =>
    new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', minimumFractionDigits: 0 }).format(n)

  return (
    <div className="bg-[#111111] border border-white/10 rounded-2xl p-6">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-sm font-medium text-[#EAEAEA] uppercase tracking-wider">Earnings</h3>
        <div className="flex gap-1 bg-black rounded-lg p-0.5 border border-white/5">
          {PERIODS.map((p) => (
            <button
              key={p.value}
              onClick={() => setPeriod(p.value)}
              className={`px-3 py-1 rounded-md text-xs font-medium transition-colors ${
                period === p.value
                  ? 'bg-white/10 text-[#EAEAEA]'
                  : 'text-[#8F8F8F] hover:text-[#EAEAEA]'
              }`}
            >
              {p.label}
            </button>
          ))}
        </div>
      </div>

      {total > 0 || dailyEarnings.length > 0 ? (
        <div className="space-y-6">
          <div className="h-24 flex items-end gap-0.5">
            {dailyEarnings.map((day, i) => {
              const height = (day.amount / maxDaily) * 100
              return (
                <div
                  key={day.date}
                  className="flex-1 rounded-t relative group"
                  style={{ height: `${Math.max(height, 2)}%`, background: 'rgba(255,255,255,0.15)' }}
                >
                  <div className="absolute -top-8 left-1/2 -translate-x-1/2 bg-[#EAEAEA] text-black text-[10px] px-2 py-0.5 rounded opacity-0 group-hover:opacity-100 whitespace-nowrap transition-opacity">
                    ${day.amount.toFixed(0)}
                  </div>
                </div>
              )
            })}
          </div>

          <div className="space-y-2">
            {breakdownItems.map((item) => (
              <div key={item.label} className="space-y-1">
                <div className="flex justify-between text-xs">
                  <span className="text-[#8F8F8F]">{item.label}</span>
                  <span className="text-[#EAEAEA] font-mono">{formatUSD(item.value)}</span>
                </div>
                <div className="h-1.5 bg-black rounded-full overflow-hidden">
                  <div
                    className="h-full bg-white/20 rounded-full transition-all duration-500"
                    style={{ width: `${item.pct}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="py-8 text-center">
          <p className="text-sm text-[#8F8F8F]">No earnings data available yet</p>
          <p className="text-xs text-[#8F8F8F]/60 mt-1">Start creating to see your earnings grow</p>
        </div>
      )}
    </div>
  )
}
