'use client'

import Link from 'next/link'
import { motion } from 'framer-motion'
import { Skeleton } from '@/components/ui/Skeleton'

export default function ShortsRail({ shorts, loading }: {
  shorts: any[]
  loading: boolean
}) {
  if (loading) {
    return (
      <section>
        <div className="flex items-center justify-between mb-5">
          <h2 className="text-lg font-black tracking-tighter" style={{ color: '#EAEAEA' }}>Shorts</h2>
        </div>
        <div className="flex gap-4 overflow-x-auto pb-2">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="shrink-0 w-32 sm:w-36">
              <Skeleton className="aspect-[9/16] w-full rounded-2xl" />
            </div>
          ))}
        </div>
      </section>
    )
  }

  if (shorts.length === 0) return null

  return (
    <section>
      <div className="flex items-center justify-between mb-5">
        <div className="flex items-center gap-3">
          <h2 className="text-lg font-black tracking-tighter" style={{ color: '#EAEAEA' }}>Shorts</h2>
          <span className="text-[9px] px-2 py-0.5 rounded-full font-mono"
            style={{ color: '#8F8F8F', backgroundColor: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.06)' }}
          >
            {shorts.length}
          </span>
        </div>
        <Link href="/shorts" className="text-[10px] transition-colors" style={{ color: '#8F8F8F' }}>
          Open full screen
        </Link>
      </div>
      <div className="flex gap-4 overflow-x-auto pb-2 scrollbar-thin"
        style={{ scrollbarWidth: 'none', msOverflowStyle: 'none' }}
      >
        {shorts.map((s, i) => (
          <motion.div
            key={s.id || i}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
            className="shrink-0 w-32 sm:w-36 group"
          >
            <Link href={s.video_url ? `/shorts` : '/shorts'}>
              <div
                className="aspect-[9/16] rounded-2xl overflow-hidden relative transition-all duration-300"
                style={{
                  backgroundColor: 'rgba(255,255,255,0.03)',
                  border: '1px solid rgba(255,255,255,0.08)',
                }}
                onMouseEnter={e => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.18)'; e.currentTarget.style.transform = 'scale(1.02)' }}
                onMouseLeave={e => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.08)'; e.currentTarget.style.transform = 'scale(1)' }}
              >
                {s.thumbnail_url ? (
                  <img src={s.thumbnail_url} alt="" loading="lazy" className="w-full h-full object-cover" />
                ) : s.video_url ? (
                  <div className="w-full h-full flex items-center justify-center">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.15)" strokeWidth="1.5">
                      <rect x="3" y="1" width="18" height="22" rx="3" />
                      <line x1="10" y1="6" x2="16" y2="10" />
                      <line x1="10" y1="10" x2="16" y2="6" />
                    </svg>
                  </div>
                ) : (
                  <div className="w-full h-full flex items-center justify-center">
                    <span className="text-2xl font-bold font-mono" style={{ color: 'rgba(255,255,255,0.06)' }}>{i + 1}</span>
                  </div>
                )}
                <div className="absolute inset-0" style={{ background: 'linear-gradient(0deg, rgba(0,0,0,0.6) 0%, transparent 50%)' }} />
                {s.duration && (
                  <span className="absolute top-2 right-2 px-1.5 py-0.5 rounded text-[8px] font-mono"
                    style={{ backgroundColor: 'rgba(0,0,0,0.6)', color: '#8F8F8F' }}
                  >
                    {s.duration}
                  </span>
                )}
                <div className="absolute bottom-0 inset-x-0 p-2">
                  <p className="text-[10px] font-semibold truncate" style={{ color: '#EAEAEA' }}>{s.title || `Short`}</p>
                  <p className="text-[8px] mt-0.5" style={{ color: '#8F8F8F' }}>{(s.views || 0).toLocaleString()} views</p>
                </div>
              </div>
            </Link>
          </motion.div>
        ))}
      </div>
    </section>
  )
}
