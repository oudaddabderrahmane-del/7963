'use client'

import { useState, useEffect, useMemo } from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import { getModel, type VehicleModel, type Company } from '@/lib/api/vehicles'
import { computeVehicleScore, compareTwoVehicles } from '@/lib/api/recommendations'
import { Skeleton } from '@/components/ui/Skeleton'

const COMPARE_KEYS = [
  { key: 'horsepower', label: 'Horsepower', fmt: (v: any) => `${v} HP` },
  { key: 'torque_nm', label: 'Torque (Nm)', fmt: (v: any) => `${v} Nm` },
  { key: 'engine_type', label: 'Engine' },
  { key: 'engine_cc', label: 'Displacement', fmt: (v: any) => `${v} cc` },
  { key: 'cylinders', label: 'Cylinders' },
  { key: 'top_speed_kmh', label: 'Top Speed', fmt: (v: any) => `${v} km/h` },
  { key: 'zero_to_hundred', label: '0-100 km/h', fmt: (v: any) => `${v}s` },
  { key: 'transmission', label: 'Transmission' },
  { key: 'drive_type', label: 'Drive Type' },
  { key: 'weight_kg', label: 'Weight', fmt: (v: any) => `${v} kg` },
  { key: 'fuel_type', label: 'Fuel' },
  { key: 'aero_score', label: 'Aero Score' },
  { key: 'track_score', label: 'Track Score' },
  { key: 'reliability_score', label: 'Reliability' },
  { key: 'safety_score', label: 'Safety' },
]

export default function ComparePage() {
  const [vehicles, setVehicles] = useState<(VehicleModel & { company: Company })[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const stored = localStorage.getItem('compare_vehicles')
    if (!stored) {
      setLoading(false)
      return
    }
    let ids: string[]
    try { ids = JSON.parse(stored) } catch { setLoading(false); return }

    Promise.all(ids.map(id => getModel(id).then(r => r.data).catch(() => null)))
      .then(results => setVehicles(results.filter(Boolean) as any))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="min-h-screen pt-20 pb-12" style={{ backgroundColor: '#090909' }}>
        <div className="max-w-[1200px] mx-auto px-6">
          <Skeleton className="h-8 w-48 mb-8" />
          <div className="grid grid-cols-3 gap-4"><Skeleton className="h-64" /><Skeleton className="h-64" /><Skeleton className="h-64" /></div>
        </div>
      </div>
    )
  }

  if (vehicles.length === 0) {
    return (
      <div className="min-h-screen pt-20 pb-12" style={{ backgroundColor: '#090909' }}>
        <div className="max-w-[1200px] mx-auto px-4 text-center py-20">
          <p className="text-sm mb-2" style={{ color: '#8F8F8F' }}>No vehicles to compare</p>
          <p className="text-xs mb-4" style={{ color: '#8F8F8F' }}>Add vehicles from their detail pages to start comparing</p>
          <Link href="/vehicles" className="text-xs font-semibold px-4 py-2 rounded-lg inline-block" style={{ backgroundColor: '#EAEAEA', color: '#090909' }}>Browse Database</Link>
        </div>
      </div>
    )
  }

  const clearAll = () => {
    localStorage.removeItem('compare_vehicles')
    setVehicles([])
  }

  return (
    <div className="min-h-screen" style={{ backgroundColor: '#090909' }}>
      <div className="max-w-[1400px] mx-auto px-4 py-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <div className="flex items-center gap-3 mb-1">
              <h1 className="text-xl font-bold" style={{ color: '#EAEAEA' }}>Compare Vehicles</h1>
              <span className="text-[10px] font-mono px-2 py-0.5 rounded" style={{ backgroundColor: 'rgba(255,255,255,0.06)', color: '#8F8F8F' }}>
                {vehicles.length} selected
              </span>
            </div>
            <p className="text-xs" style={{ color: '#8F8F8F' }}>Side-by-side specification comparison</p>
          </div>
          <div className="flex items-center gap-2">
            <button onClick={clearAll}
              className="px-4 py-2 rounded-lg text-[10px] font-medium transition-all"
              style={{ color: '#8F8F8F', border: '1px solid rgba(255,255,255,0.08)' }}
            >Clear All</button>
            <Link href="/vehicles" className="px-4 py-2 rounded-lg text-[10px] font-medium transition-all"
              style={{ color: '#8F8F8F', border: '1px solid rgba(255,255,255,0.08)' }}
            >Add More</Link>
          </div>
        </div>

        {vehicles.length === 2 && (() => {
          const result = compareTwoVehicles(vehicles[0], vehicles[1])
          const better = result.better
          const worse = result.worse
          const winnerName = better.model_name || 'Vehicle A'
          const loserName = worse.model_name || 'Vehicle B'
          return (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="bg-[#111111] border border-white/10 rounded-2xl p-5 mb-6"
            >
              <div className="flex items-center gap-2 mb-4">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5">
                  <path d="M12 2a4 4 0 014 4c0 2-2 4-4 4s-4-2-4-4 2-4 4-4z" />
                  <path d="M16 14h-8a4 4 0 00-4 4v2h16v-2a4 4 0 00-4-4z" />
                </svg>
                <span className="text-sm font-medium text-[#EAEAEA]">AI Comparison</span>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {[better, worse].map((v, i) => {
                  const isBetter = i === 0
                  const id = v.id
                  const wins = result.categoryWins[id]
                  const score = result.totalScore[id]
                  return (
                    <div key={v.id} className={`rounded-xl p-4 ${isBetter ? 'bg-white/[0.04] border border-white/10' : 'bg-black border border-white/5'}`}>
                      <div className="flex items-center gap-2 mb-2">
                        {isBetter && (
                          <span className="text-[10px] font-bold uppercase tracking-wider text-[#EAEAEA] px-2 py-0.5 rounded-full bg-white/10">Winner</span>
                        )}
                        <span className="text-xs text-[#8F8F8F]">Score {score}/100</span>
                      </div>
                      <p className="text-sm font-semibold text-[#EAEAEA]">{v.model_name}</p>
                      <div className="flex items-center gap-2 mt-2">
                        <div className="flex-1 h-1.5 bg-black rounded-full overflow-hidden">
                          <div className="h-full bg-white/30 rounded-full" style={{ width: `${score}%` }} />
                        </div>
                      </div>
                      {wins.length > 0 && (
                        <div className="flex flex-wrap gap-1 mt-3">
                          {wins.slice(0, 4).map((w) => (
                            <span key={w} className="px-2 py-0.5 rounded text-[10px] bg-white/[0.04] text-[#8F8F8F]">{w}</span>
                          ))}
                        </div>
                      )}
                    </div>
                  )
                })}
              </div>
            </motion.div>
          )
        })()}

        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr>
                <th className="text-left py-3 pr-4 text-[10px] font-semibold uppercase tracking-wider" style={{ color: '#8F8F8F', borderBottom: '1px solid rgba(255,255,255,0.08)' }}>
                  Specification
                </th>
                {vehicles.map(v => (
                  <th key={v.id} className="text-center py-3 px-3 min-w-[200px]" style={{ borderBottom: '1px solid rgba(255,255,255,0.08)' }}>
                    <Link href={`/vehicles/${v.id}`} className="hover:underline">
                      <p className="text-sm font-semibold" style={{ color: '#EAEAEA' }}>{v.model_name}{v.trim ? ` ${v.trim}` : ''}</p>
                      <p className="text-[10px] mt-0.5" style={{ color: '#8F8F8F' }}>{v.company?.name || ''}</p>
                    </Link>
                    <div className="mt-2 h-12 flex items-center justify-center opacity-20">
                      <svg viewBox="0 0 200 100" className="w-full h-full">
                        <rect x="10" y="30" width="180" height="40" rx="8" fill="none" stroke="#EAEAEA" strokeWidth="1" />
                        <circle cx="50" cy="75" r="15" fill="none" stroke="#EAEAEA" strokeWidth="1" />
                        <circle cx="150" cy="75" r="15" fill="none" stroke="#EAEAEA" strokeWidth="1" />
                      </svg>
                    </div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {COMPARE_KEYS.map(({ key, label, fmt }) => {
                const values = vehicles.map(v => {
                  const val = v[key as keyof typeof v]
                  return val != null ? (fmt ? fmt(val) : String(val)) : '—'
                })
                const unique = new Set(values)
                return (
                  <tr key={key}>
                    <td className="py-3 pr-4 text-[11px] font-medium whitespace-nowrap" style={{ color: '#8F8F8F', borderBottom: '1px solid rgba(255,255,255,0.04)' }}>
                      {label}
                    </td>
                    {values.map((val, i) => (
                      <td key={i} className="text-center py-3 px-3 text-xs font-mono" style={{
                        color: unique.size > 1 && val !== '—' ? '#EAEAEA' : '#8F8F8F',
                        borderBottom: '1px solid rgba(255,255,255,0.04)',
                        fontWeight: unique.size > 1 && val !== '—' ? 600 : 400,
                      }}>
                        {val}
                      </td>
                    ))}
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>

        <div className="mt-8 text-center">
          <Link href="/vehicles" className="text-[10px] transition-colors" style={{ color: '#8F8F8F' }}>← Back to Database</Link>
        </div>
      </div>
    </div>
  )
}
