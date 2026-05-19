'use client'

import Link from 'next/link'
import { motion } from 'framer-motion'
import { Skeleton } from '@/components/ui/Skeleton'

export default function LiveCarousel({ streams, loading }: {
  streams: any[]
  loading: boolean
}) {
  if (loading) return <Skeleton className="h-40 w-full" />
  if (streams.length === 0) return null

  return (
    <section>
      <div className="flex items-center justify-between mb-5">
        <div className="flex items-center gap-3">
          <h2 className="text-lg font-black tracking-tighter" style={{ color: '#EAEAEA' }}>Live Now</h2>
          <span className="flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[9px] font-semibold uppercase tracking-wider"
            style={{ color: '#EAEAEA', backgroundColor: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)' }}
          >
            <span className="w-1.5 h-1.5 rounded-full animate-pulse" style={{ backgroundColor: '#EAEAEA' }} />
            {streams.length}
          </span>
        </div>
        <Link href="/streaming" className="text-[10px] transition-colors" style={{ color: '#8F8F8F' }}>
          View all
        </Link>
      </div>
      <div className="flex gap-4 overflow-x-auto pb-2" style={{ scrollbarWidth: 'none', msOverflowStyle: 'none' }}>
        {streams.map((s, i) => (
          <motion.div
            key={s.id || i}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.05 }}
            className="shrink-0 w-56 sm:w-64 group"
          >
            <Link href={`/streaming/${s.id || s.stream_id}`}>
              <div
                className="relative aspect-video rounded-xl overflow-hidden transition-all duration-300"
                style={{
                  backgroundColor: 'rgba(255,255,255,0.03)',
                  border: '1px solid rgba(255,255,255,0.08)',
                }}
                onMouseEnter={e => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.18)'; e.currentTarget.style.transform = 'scale(1.02)' }}
                onMouseLeave={e => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.08)'; e.currentTarget.style.transform = 'scale(1)' }}
              >
                {s.thumbnail_url && (
                  <img src={s.thumbnail_url} alt="" loading="lazy" className="w-full h-full object-cover absolute inset-0" />
                )}
                <div className="absolute inset-0 flex items-center justify-center">
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.1)" strokeWidth="1.5">
                    <polygon points="5 3 19 12 5 21 5 3" fill="rgba(255,255,255,0.05)" />
                  </svg>
                </div>
                <div className="absolute top-2 left-2 flex items-center gap-1.5 px-2 py-0.5 rounded text-[8px] font-semibold"
                  style={{ backgroundColor: 'rgba(0,0,0,0.7)', color: '#EAEAEA' }}
                >
                  <span className="w-1 h-1 rounded-full animate-pulse" style={{ backgroundColor: '#EAEAEA' }} />
                  LIVE
                </div>
                <div className="absolute bottom-2 right-2 px-1.5 py-0.5 rounded text-[8px] font-mono"
                  style={{ backgroundColor: 'rgba(0,0,0,0.6)', color: '#8F8F8F' }}
                >
                  {(s.viewer_count || s.peak_viewers || 0).toLocaleString()} viewers
                </div>
                {s.telemetry && (
                  <div className="absolute bottom-2 left-2 flex gap-1">
                    <span className="w-1 h-3 rounded-sm" style={{ backgroundColor: 'rgba(255,255,255,0.2)' }} />
                    <span className="w-2 h-3 rounded-sm" style={{ backgroundColor: 'rgba(255,255,255,0.3)' }} />
                    <span className="w-1.5 h-3 rounded-sm" style={{ backgroundColor: 'rgba(255,255,255,0.2)' }} />
                  </div>
                )}
              </div>
              <p className="text-xs font-semibold mt-2 truncate" style={{ color: '#EAEAEA' }}>{s.title || 'Untitled Stream'}</p>
              <div className="flex items-center gap-2 mt-0.5">
                <span className="text-[10px]" style={{ color: '#8F8F8F' }}>{s.user_id || 'Anonymous'}</span>
                {s.track_name && (
                  <>
                    <span className="text-[6px]" style={{ color: 'rgba(255,255,255,0.15)' }}>●</span>
                    <span className="text-[10px]" style={{ color: '#8F8F8F' }}>{s.track_name}</span>
                  </>
                )}
              </div>
            </Link>
          </motion.div>
        ))}
      </div>
    </section>
  )
}
