'use client'

import { useState, useEffect } from 'react'
import { useParams } from 'next/navigation'
import Link from 'next/link'
import { motion } from 'framer-motion'
import { getCompany, type Company, type VehicleModel } from '@/lib/api/vehicles'
import { Skeleton } from '@/components/ui/Skeleton'

export default function CompanyDetailPage() {
  const params = useParams()
  const [company, setCompany] = useState<(Company & { models: VehicleModel[] }) | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!params.id) return
    setLoading(true)
    getCompany(params.id as string)
      .then(r => setCompany(r.data))
      .catch(() => setCompany(null))
      .finally(() => setLoading(false))
  }, [params.id])

  if (loading) return (
    <div className="min-h-screen bg-black pt-20 pb-12">
      <div className="max-w-[1200px] mx-auto px-6">
        <Skeleton className="h-8 w-48 mb-4" />
        <Skeleton className="h-8 w-64 mb-6" />
        <div className="grid grid-cols-2 gap-4"><Skeleton className="h-32" /><Skeleton className="h-32" /></div>
      </div>
    </div>
  )

  if (!company) return (
    <div className="min-h-screen bg-black pt-20 pb-12 flex items-center justify-center">
      <p className="text-white/20">Company not found</p>
    </div>
  )

  return (
    <div className="min-h-screen bg-black pt-20 pb-12">
      <div className="grain-overlay" />
      <div className="max-w-[1200px] mx-auto px-4 sm:px-6">
        <div className="flex items-center gap-2 text-[10px] text-white/30 mb-6">
          <Link href="/vehicles" className="hover:text-white/60 transition-colors">Database</Link>
          <span>/</span>
          <span className="text-white/60">{company.name}</span>
        </div>

        <div className="relative h-40 sm:h-48 rounded-2xl overflow-hidden bg-gradient-to-br from-zinc-900 to-black border border-white/10 mb-8 flex items-center justify-center">
          <div className="absolute bottom-4 left-4">
            <h1 className="text-2xl sm:text-3xl font-black text-white">{company.name}</h1>
            <div className="flex items-center gap-3 text-xs text-white/40 mt-1">
              {company.country && <span>{company.country}</span>}
              {company.category && <span className="capitalize px-2 py-0.5 rounded bg-white/[0.06]">{company.category}</span>}
              {company.founded_year && <span>Since {company.founded_year}</span>}
              {company.verified && <span className="text-white/50">✓ Verified</span>}
            </div>
          </div>
          {company.models && (
            <div className="absolute bottom-4 right-4 px-4 py-2 rounded-xl bg-black/60 backdrop-blur border border-white/10 text-center">
              <p className="text-xl font-bold font-mono text-white">{company.models.length}</p>
              <p className="text-[8px] text-white/30 uppercase tracking-wider">Models</p>
            </div>
          )}
        </div>

        {company.description && (
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="glass-card mb-8">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-white/40 mb-2">About</h3>
            <p className="text-sm text-white/60 leading-relaxed">{company.description}</p>
            {company.website && (
              <a href={company.website} target="_blank" rel="noopener noreferrer" className="inline-block mt-3 text-xs text-white/40 hover:text-white/60 transition-colors">
                {company.website}
              </a>
            )}
          </motion.div>
        )}

        {company.models && company.models.length > 0 && (
          <div>
            <h2 className="section-title !text-lg mb-6">Models ({company.models.length})</h2>
            <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
              {company.models.map((m, i) => (
                <motion.div
                  key={m.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: i * 0.03 }}
                  className="glass-card !p-0 overflow-hidden group hover:scale-[1.02] transition-all"
                >
                  <Link href={`/vehicles/${m.id}`}>
                    <div className="h-32 bg-gradient-to-br from-black to-zinc-900 relative flex items-center justify-center">
                      <svg viewBox="0 0 200 100" className="w-3/4 h-auto opacity-15">
                        <rect x="10" y="30" width="180" height="40" rx="8" fill="none" stroke="white" strokeWidth="1" />
                        <circle cx="50" cy="75" r="15" fill="none" stroke="white" strokeWidth="1" />
                        <circle cx="150" cy="75" r="15" fill="none" stroke="white" strokeWidth="1" />
                      </svg>
                    </div>
                    <div className="p-3">
                      <h3 className="text-sm font-semibold text-white/90 truncate">{m.model_name}</h3>
                      <div className="flex items-center gap-2 mt-1 text-[9px] text-white/30">
                        {m.year_start && <span>{m.year_start}</span>}
                        {m.category && <span className="capitalize">{m.category}</span>}
                        {m.horsepower && <span className="font-mono">{m.horsepower} HP</span>}
                      </div>
                    </div>
                  </Link>
                </motion.div>
              ))}
            </div>
          </div>
        )}

        <div className="mt-8 text-center">
          <Link href="/vehicles" className="text-[10px] text-white/30 hover:text-white/60 transition-colors">← Back to Database</Link>
        </div>
      </div>
    </div>
  )
}
