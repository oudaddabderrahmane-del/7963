'use client'

import { useState, useEffect, useCallback } from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import { listModels, listCompanies, getDatabaseStats, type VehicleModel, type Company, type DatabaseStats } from '@/lib/api/vehicles'
import { Skeleton } from '@/components/ui/Skeleton'

const CATEGORIES = ['all', 'cars', 'motorcycles', 'supercars', 'hypercars', 'electric', 'trucks', 'suv', 'pickup', 'luxury', 'commercial']
const SORT_OPTIONS = [
  { value: 'model_name', label: 'Name' },
  { value: 'horsepower', label: 'Horsepower' },
  { value: 'year_start', label: 'Year' },
  { value: 'top_speed', label: 'Top Speed' },
]

export default function VehiclesPage() {
  const [models, setModels] = useState<VehicleModel[]>([])
  const [companies, setCompanies] = useState<Company[]>([])
  const [stats, setStats] = useState<DatabaseStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('all')
  const [sortBy, setSortBy] = useState('model_name')
  const [page, setPage] = useState(1)
  const [total, setTotal] = useState(0)
  const [activeView, setActiveView] = useState<'models' | 'companies'>('models')

  useEffect(() => {
    getDatabaseStats().then(r => setStats(r.data)).catch(() => {})
  }, [])

  const fetchData = useCallback(async () => {
    setLoading(true)
    try {
      if (activeView === 'models') {
        const res = await listModels({
          page, page_size: 24, search: search || undefined,
          category: category !== 'all' ? category : undefined,
          sort_by: sortBy,
        })
        setModels(res.data)
        setTotal(res.total)
      } else {
        const res = await listCompanies({
          page, page_size: 24, search: search || undefined,
          category: category !== 'all' ? category : undefined,
        })
        setCompanies(res.data)
        setTotal(res.total)
      }
    } catch { /* noop */ }
    finally { setLoading(false) }
  }, [activeView, page, search, category, sortBy])

  useEffect(() => { fetchData() }, [fetchData])
  useEffect(() => { setPage(1) }, [search, category, activeView, sortBy])

  const pages = Math.ceil(total / 24)

  return (
    <div className="min-h-screen bg-black pt-20 pb-24">
      <div className="grain-overlay" />
      <div className="fixed inset-0 bg-gradient-radial from-transparent via-black/80 to-black pointer-events-none" />

      <div className="max-w-[1440px] mx-auto px-4 sm:px-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
          <div>
            <div className="flex items-center gap-3 mb-1">
              <h1 className="section-title !mb-0">Vehicle Database</h1>
              {stats && (
                <span className="px-2 py-0.5 rounded-full bg-white/[0.06] border border-white/10 text-[9px] text-white/40 font-mono">
                  {stats.models.toLocaleString()} models
                </span>
              )}
            </div>
            <p className="section-subtitle">Explore specs, telemetry, and comparisons across every machine</p>
          </div>
          <Link href="/vehicles/tracks" className="px-5 py-2.5 rounded-xl border border-white/10 text-white/50 hover:text-white hover:border-white/20 text-xs transition-all text-center">
            View Tracks
          </Link>
        </div>

        {/* Stats bar */}
        {stats && (
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-8">
            {[
              { label: 'Companies', value: stats.companies.toLocaleString() },
              { label: 'Models', value: stats.models.toLocaleString() },
              { label: 'Tracks', value: stats.tracks.toLocaleString() },
              { label: 'Categories', value: stats.top_categories.length.toString() },
            ].map(s => (
              <div key={s.label} className="p-3 rounded-xl bg-white/[0.03] border border-white/10 text-center">
                <p className="text-lg font-bold font-mono text-white/80">{s.value}</p>
                <p className="text-[9px] text-white/30 uppercase tracking-wider mt-0.5">{s.label}</p>
              </div>
            ))}
          </div>
        )}

        {/* View toggle + Search + Filters */}
        <div className="space-y-4 mb-8">
          <div className="flex gap-2">
            {(['models', 'companies'] as const).map(v => (
              <button key={v} onClick={() => setActiveView(v)}
                className={`px-5 py-2 rounded-full text-[10px] font-semibold uppercase tracking-wider transition-all ${
                  activeView === v ? 'bg-white text-black' : 'bg-white/[0.04] border border-white/10 text-white/40'
                }`}
              >
                {v}
              </button>
            ))}
          </div>

          <div className="flex flex-wrap gap-3 items-center">
            <div className="relative flex-1 min-w-[200px] max-w-sm">
              <input value={search} onChange={e => setSearch(e.target.value)}
                className="w-full px-4 py-2.5 pl-10 rounded-xl bg-white/[0.04] border border-white/10 text-white/70 placeholder-white/20 text-sm focus:outline-none focus:border-white/20"
                placeholder={`Search ${activeView}...`} />
              <svg className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
              </svg>
            </div>

            <div className="flex gap-2 overflow-x-auto pb-1 scrollbar-thin">
              {CATEGORIES.map(c => (
                <button key={c} onClick={() => setCategory(c)}
                  className={`shrink-0 px-3 py-1.5 rounded-full text-[9px] font-semibold uppercase tracking-wider transition-all ${
                    category === c ? 'bg-white/10 border border-white/20 text-white' : 'bg-white/[0.04] border border-white/10 text-white/40 hover:text-white/60'
                  }`}
                >{c}</button>
              ))}
            </div>

            {activeView === 'models' && (
              <select value={sortBy} onChange={e => setSortBy(e.target.value)}
                className="px-3 py-2 rounded-xl bg-white/[0.04] border border-white/10 text-white/50 text-[10px] focus:outline-none"
              >
                {SORT_OPTIONS.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
              </select>
            )}
          </div>
        </div>

        {/* Content */}
        {loading ? (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {Array.from({ length: 8 }).map((_, i) => (
              <div key={i} className="glass-card !p-0 overflow-hidden">
                <Skeleton className="h-40 w-full !rounded-none" />
                <div className="p-4 space-y-2"><Skeleton className="h-4 w-3/4" /><Skeleton className="h-3 w-full" /><Skeleton className="h-3 w-1/2" /></div>
              </div>
            ))}
          </div>
        ) : activeView === 'models' ? (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {models.map((m, i) => (
              <motion.div
                key={m.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.02 }}
                className="glass-card !p-0 overflow-hidden group hover:scale-[1.02] transition-all duration-300"
              >
                <Link href={`/vehicles/${m.id}`}>
                  <div className="h-40 bg-gradient-to-br from-black to-zinc-900 relative flex items-center justify-center overflow-hidden">
                    <svg viewBox="0 0 200 100" className="w-3/4 h-auto opacity-20 group-hover:opacity-30 transition-opacity">
                      <rect x="10" y="30" width="180" height="40" rx="8" fill="none" stroke="white" strokeWidth="1" />
                      <circle cx="50" cy="75" r="15" fill="none" stroke="white" strokeWidth="1" />
                      <circle cx="150" cy="75" r="15" fill="none" stroke="white" strokeWidth="1" />
                    </svg>
                    {m.category && <span className="absolute top-3 left-3 px-2 py-0.5 rounded bg-white/10 text-[8px] text-white/70 font-semibold">{m.category}</span>}
                    {m.year_start && <span className="absolute top-3 right-3 px-2 py-0.5 rounded bg-white/[0.06] text-[8px] text-white/40">{m.year_start}</span>}
                    {m.horsepower && (
                      <div className="absolute bottom-3 right-3 px-2 py-1 rounded bg-black/60 backdrop-blur-sm">
                        <p className="text-[9px] font-mono text-white/80 font-bold">{m.horsepower} HP</p>
                      </div>
                    )}
                  </div>
                  <div className="p-4">
                    <p className="text-[10px] text-white/30 truncate">{m.company?.name || '—'}</p>
                    <h3 className="text-sm font-semibold text-white/90 truncate group-hover:text-white transition-colors">{m.model_name}{m.trim ? ` ${m.trim}` : ''}</h3>
                    <div className="flex items-center gap-3 mt-2 text-[9px] text-white/25 font-mono">
                      {m.engine_type && <span>{m.engine_type}</span>}
                      {m.body_type && <span>{m.body_type}</span>}
                      {m.fuel_type && <span className="capitalize">{m.fuel_type}</span>}
                    </div>
                  </div>
                </Link>
              </motion.div>
            ))}
          </div>
        ) : (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {companies.map((c, i) => (
              <motion.div
                key={c.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.02 }}
                className="glass-card group hover:scale-[1.02] transition-all duration-300"
              >
                <Link href={`/vehicles/companies/${c.id}`}>
                  <div className="flex items-center gap-3 mb-3">
                    <div className="w-12 h-12 rounded-xl bg-white/[0.06] flex items-center justify-center text-lg font-bold text-white/40 shrink-0">
                      {c.name?.charAt(0) || 'C'}
                    </div>
                    <div className="min-w-0 flex-1">
                      <p className="text-sm font-semibold text-white truncate">{c.name}</p>
                      <div className="flex items-center gap-2 text-[9px] text-white/30">
                        {c.country && <span>{c.country}</span>}
                        {c.category && <span className="capitalize">{c.category}</span>}
                        {c.verified && <span className="text-white/50">✓ Verified</span>}
                      </div>
                    </div>
                  </div>
                  {c.description && <p className="text-[10px] text-white/40 leading-relaxed line-clamp-2 mb-3">{c.description}</p>}
                  {c.founded_year && <p className="text-[9px] text-white/20">Founded {c.founded_year}</p>}
                </Link>
              </motion.div>
            ))}
          </div>
        )}

        {/* Pagination */}
        {pages > 1 && (
          <div className="flex items-center justify-center gap-2 mt-10">
            <button onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}
              className="px-4 py-2 rounded-lg bg-white/[0.04] border border-white/10 text-white/40 hover:text-white text-xs disabled:opacity-30 transition-all"
            >Previous</button>
            {Array.from({ length: Math.min(pages, 10) }).map((_, i) => {
              const p = Math.max(1, Math.min(pages - 9, page - 5)) + i
              if (p > pages) return null
              return (
                <button key={p} onClick={() => setPage(p)}
                  className={`w-9 h-9 rounded-lg text-xs font-mono transition-all ${
                    page === p ? 'bg-white text-black font-bold' : 'bg-white/[0.04] border border-white/10 text-white/40 hover:text-white'
                  }`}
                >{p}</button>
              )
            })}
            <button onClick={() => setPage(p => Math.min(pages, p + 1))} disabled={page === pages}
              className="px-4 py-2 rounded-lg bg-white/[0.04] border border-white/10 text-white/40 hover:text-white text-xs disabled:opacity-30 transition-all"
            >Next</button>
          </div>
        )}

        {!loading && models.length === 0 && companies.length === 0 && (
          <div className="text-center py-20">
            <p className="text-white/20 text-sm">No results found</p>
          </div>
        )}
      </div>
    </div>
  )
}
