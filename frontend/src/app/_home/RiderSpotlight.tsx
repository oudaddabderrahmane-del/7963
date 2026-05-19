'use client'

import { useState } from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import { Skeleton } from '@/components/ui/Skeleton'
import { scoutRider } from '@/lib/api/social'

export default function RiderSpotlight({ riders, loading }: {
  riders: any[]
  loading: boolean
}) {
  const [scouted, setScouted] = useState<Set<string>>(new Set())

  if (loading) return <Skeleton className="h-48 w-full" />
  if (riders.length === 0) return null

  const handleScout = async (riderId: string) => {
    try { await scoutRider(riderId); setScouted(prev => new Set(prev).add(riderId)) } catch { /* noop */ }
  }

  return (
    <section id="riders">
      <div className="flex items-center justify-between mb-5">
        <div className="flex items-center gap-3">
          <h2 className="text-lg font-black tracking-tighter" style={{ color: '#EAEAEA' }}>Rider Spotlight</h2>
          <span className="text-[9px] px-2 py-0.5 rounded-full font-mono"
            style={{ color: '#8F8F8F', backgroundColor: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.06)' }}
          >
            TOP {riders.length}
          </span>
        </div>
        <Link href="/leaderboard" className="text-[10px] transition-colors" style={{ color: '#8F8F8F' }}>
          Full leaderboard
        </Link>
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {riders.slice(0, 8).map((r, i) => (
          <motion.div
            key={r.id || r.user_id || i}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
            className="relative rounded-2xl p-5 overflow-hidden transition-all duration-300"
            style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
            onMouseEnter={e => e.currentTarget.style.borderColor = 'rgba(255,255,255,0.15)'}
            onMouseLeave={e => e.currentTarget.style.borderColor = 'rgba(255,255,255,0.08)'}
          >
            <div className="absolute top-0 left-0 w-8 h-8 flex items-center justify-center text-[10px] font-bold font-mono"
              style={{ backgroundColor: '#EAEAEA', color: '#090909' }}
            >
              #{i + 1}
            </div>
            <div className="flex items-center gap-3 mt-2 mb-4">
              <div
                className="w-12 h-12 rounded-full overflow-hidden shrink-0"
                style={{ backgroundColor: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.1)' }}
              >
                {(r.profile_image || r.photoURL) ? (
                  <img src={r.profile_image || r.photoURL} alt="" loading="lazy" className="w-full h-full object-cover" />
                ) : (
                  <div className="w-full h-full flex items-center justify-center text-sm font-bold" style={{ color: '#8F8F8F' }}>
                    {r.name?.charAt(0) || r.username?.charAt(0) || 'R'}
                  </div>
                )}
              </div>
              <div className="min-w-0 flex-1">
                <p className="text-sm font-semibold truncate" style={{ color: '#EAEAEA' }}>{r.name || r.username || `Rider #${i + 1}`}</p>
                <div className="flex items-center gap-2 text-[9px]" style={{ color: '#8F8F8F' }}>
                  <span>{(r.followers_count || 0).toLocaleString()} followers</span>
                  {r.country && <><span style={{ color: 'rgba(255,255,255,0.15)' }}>●</span><span>{r.country}</span></>}
                </div>
              </div>
            </div>
            <div className="grid grid-cols-3 gap-2 mb-4 text-center">
              {[
                { label: 'Consistency', value: r.consistency_score ? `${r.consistency_score}%` : '—' },
                { label: 'Track Skill', value: r.speed_score ? `${r.speed_score}%` : '—' },
                { label: 'Engagement', value: r.engagement_rate ? `${(r.engagement_rate * 100).toFixed(0)}%` : '—' },
              ].map(m => (
                <div key={m.label} className="p-1.5 rounded-lg" style={{ backgroundColor: 'rgba(255,255,255,0.03)' }}>
                  <p className="text-[9px] font-mono" style={{ color: '#8F8F8F' }}>{m.value}</p>
                  <p className="text-[7px] uppercase tracking-wider" style={{ color: 'rgba(255,255,255,0.2)' }}>{m.label}</p>
                </div>
              ))}
            </div>
            <button
              onClick={() => handleScout(r.id || r.user_id)}
              disabled={scouted.has(r.id || r.user_id)}
              className="w-full py-2 rounded-lg text-[10px] font-semibold uppercase tracking-wider transition-all"
              style={{
                color: scouted.has(r.id || r.user_id) ? '#8F8F8F' : '#EAEAEA',
                border: '1px solid rgba(255,255,255,0.1)',
                backgroundColor: scouted.has(r.id || r.user_id) ? 'rgba(255,255,255,0.04)' : 'transparent',
              }}
              onMouseEnter={e => { if (!scouted.has(r.id || r.user_id)) { e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.08)'; e.currentTarget.style.borderColor = 'rgba(255,255,255,0.2)' } }}
              onMouseLeave={e => { if (!scouted.has(r.id || r.user_id)) { e.currentTarget.style.backgroundColor = 'transparent'; e.currentTarget.style.borderColor = 'rgba(255,255,255,0.1)' } }}
            >
              {scouted.has(r.id || r.user_id) ? 'Scouted' : 'Scout Rider'}
            </button>
          </motion.div>
        ))}
      </div>
    </section>
  )
}
