'use client'

import { useState } from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import { Skeleton } from '@/components/ui/Skeleton'

const TABS = ['Engineering', 'Medical', 'Telemetry']

export default function EngineeringHub({ items, loading }: {
  items: any[]
  loading: boolean
}) {
  const [tab, setTab] = useState('Engineering')

  if (loading) return <Skeleton className="h-40 w-full" />
  if (items.length === 0) return null

  return (
    <section id="engineering">
      <div className="flex items-center justify-between mb-5">
        <div>
          <h2 className="text-lg font-black tracking-tighter" style={{ color: '#EAEAEA' }}>Engineering Hub</h2>
          <p className="text-[10px] mt-0.5" style={{ color: '#8F8F8F' }}>Technical analysis, research, and telemetry insights</p>
        </div>
        <Link href="/engineering" className="text-[10px] transition-colors shrink-0" style={{ color: '#8F8F8F' }}>
          Enter hub
        </Link>
      </div>

      <div className="flex gap-2 overflow-x-auto pb-3 mb-4" style={{ scrollbarWidth: 'none' }}>
        {TABS.map(t => (
          <button key={t} onClick={() => setTab(t)}
            className="shrink-0 px-4 py-1.5 rounded-full text-[9px] font-semibold uppercase tracking-wider transition-all whitespace-nowrap"
            style={{
              backgroundColor: tab === t ? '#EAEAEA' : 'rgba(255,255,255,0.04)',
              color: tab === t ? '#090909' : '#8F8F8F',
              border: tab === t ? 'none' : '1px solid rgba(255,255,255,0.08)',
            }}
          >
            {t}
          </button>
        ))}
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {items.slice(0, 3).map((item, i) => (
          <motion.div
            key={item.id || i}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
            className="rounded-2xl p-5 transition-all duration-300"
            style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
            onMouseEnter={e => e.currentTarget.style.borderColor = 'rgba(255,255,255,0.15)'}
            onMouseLeave={e => e.currentTarget.style.borderColor = 'rgba(255,255,255,0.08)'}
          >
            <div className="flex items-center gap-2 mb-3">
              <span className="text-[9px] uppercase tracking-wider font-mono" style={{ color: '#8F8F8F' }}>
                {item.category || tab}
              </span>
              {item.difficulty && (
                <span className="text-[8px] px-1.5 py-0.5 rounded" style={{ backgroundColor: 'rgba(255,255,255,0.04)', color: 'rgba(255,255,255,0.3)' }}>
                  {item.difficulty}
                </span>
              )}
            </div>
            <h3 className="text-sm font-semibold mb-2" style={{ color: '#EAEAEA' }}>{item.title || 'Engineering Insight'}</h3>
            <p className="text-[10px] leading-relaxed line-clamp-2" style={{ color: '#8F8F8F' }}>{item.description || item.summary || item.content || ''}</p>
            <div className="flex items-center gap-3 mt-3 text-[8px]" style={{ color: 'rgba(255,255,255,0.2)' }}>
              <span>{(item.views || 0).toLocaleString()} views</span>
              {item.read_time && <span>{item.read_time} min read</span>}
              {item.author && <span>{item.author}</span>}
            </div>
          </motion.div>
        ))}
      </div>
    </section>
  )
}
