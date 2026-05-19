'use client'

import { useState } from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import { Skeleton } from '@/components/ui/Skeleton'
import { followCompany } from '@/lib/api/social'

const FILTERS = ['All', 'Automotive', 'Motorcycle', 'Cycling', 'Trucking', 'Motorsport']

export default function CompanyShowcase({ companies, loading }: {
  companies: any[]
  loading: boolean
}) {
  const [filter, setFilter] = useState('All')
  const [following, setFollowing] = useState<Set<string>>(new Set())

  if (loading) return <Skeleton className="h-48 w-full" />
  if (companies.length === 0) return null

  const filtered = filter === 'All' ? companies : companies.filter(c =>
    (c.industry || c.category || '').toLowerCase() === filter.toLowerCase()
  )

  const handleFollow = async (id: string) => {
    try { await followCompany(id); setFollowing(prev => new Set(prev).add(id)) } catch { /* noop */ }
  }

  return (
    <section id="companies">
      <div className="flex items-center justify-between mb-5">
        <div className="flex items-center gap-3">
          <h2 className="text-lg font-black tracking-tighter" style={{ color: '#EAEAEA' }}>Featured Companies</h2>
          <span className="text-[9px] px-2 py-0.5 rounded-full font-mono"
            style={{ color: '#8F8F8F', backgroundColor: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.06)' }}
          >
            {companies.length}
          </span>
        </div>
        <Link href="/companies" className="text-[10px] transition-colors" style={{ color: '#8F8F8F' }}>
          View all
        </Link>
      </div>

      <div className="flex gap-2 overflow-x-auto pb-3 mb-4" style={{ scrollbarWidth: 'none' }}>
        {FILTERS.map(f => (
          <button key={f} onClick={() => setFilter(f)}
            className="shrink-0 px-3 py-1.5 rounded-full text-[9px] font-semibold uppercase tracking-wider transition-all whitespace-nowrap"
            style={{
              backgroundColor: filter === f ? '#EAEAEA' : 'rgba(255,255,255,0.04)',
              color: filter === f ? '#090909' : '#8F8F8F',
              border: filter === f ? 'none' : '1px solid rgba(255,255,255,0.08)',
            }}
          >
            {f}
          </button>
        ))}
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {filtered.slice(0, 6).map((c, i) => (
          <motion.div
            key={c.id || i}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
            className="rounded-2xl p-5 transition-all duration-300"
            style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
            onMouseEnter={e => e.currentTarget.style.borderColor = 'rgba(255,255,255,0.15)'}
            onMouseLeave={e => e.currentTarget.style.borderColor = 'rgba(255,255,255,0.08)'}
          >
            <div className="flex items-center gap-3 mb-3">
              <div className="w-12 h-12 rounded-xl flex items-center justify-center text-lg font-bold shrink-0"
                style={{ backgroundColor: 'rgba(255,255,255,0.04)', color: '#8F8F8F' }}
              >
                {c.name?.charAt(0) || c.company_name?.charAt(0) || 'C'}
              </div>
              <div className="min-w-0 flex-1">
                <p className="text-sm font-semibold truncate" style={{ color: '#EAEAEA' }}>{c.name || c.company_name || `Company`}</p>
                <p className="text-[9px] capitalize" style={{ color: '#8F8F8F' }}>{c.industry || c.category || 'Motorsport'}</p>
              </div>
            </div>
            {(c.bio || c.description) && (
              <p className="text-[10px] leading-relaxed line-clamp-2 mb-3" style={{ color: '#8F8F8F' }}>{c.bio || c.description}</p>
            )}
            {c.open_positions !== undefined && (
              <p className="text-[9px] mb-3" style={{ color: 'rgba(255,255,255,0.25)' }}>{c.open_positions} open positions</p>
            )}
            <div className="flex gap-2">
              <button onClick={() => handleFollow(c.id)}
                disabled={following.has(c.id)}
                className="flex-1 py-2 rounded-lg text-[9px] font-semibold uppercase tracking-wider transition-all"
                style={{
                  color: following.has(c.id) ? '#8F8F8F' : '#EAEAEA',
                  border: '1px solid rgba(255,255,255,0.1)',
                  backgroundColor: following.has(c.id) ? 'rgba(255,255,255,0.04)' : 'transparent',
                }}
                onMouseEnter={e => { if (!following.has(c.id)) { e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.08)'; e.currentTarget.style.borderColor = 'rgba(255,255,255,0.2)' } }}
                onMouseLeave={e => { if (!following.has(c.id)) { e.currentTarget.style.backgroundColor = 'transparent'; e.currentTarget.style.borderColor = 'rgba(255,255,255,0.1)' } }}
              >
                {following.has(c.id) ? 'Following' : 'Follow'}
              </button>
              <Link href={`/companies/${c.id}`}
                className="flex-1 py-2 rounded-lg text-[9px] font-semibold uppercase tracking-wider text-center transition-all"
                style={{ backgroundColor: 'rgba(255,255,255,0.04)', color: '#8F8F8F' }}
                onMouseEnter={e => { e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.08)'; e.currentTarget.style.color = '#EAEAEA' }}
                onMouseLeave={e => { e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.04)'; e.currentTarget.style.color = '#8F8F8F' }}
              >
                View Jobs
              </Link>
            </div>
          </motion.div>
        ))}
      </div>
    </section>
  )
}
