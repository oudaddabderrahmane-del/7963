'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import { getActiveStreams } from '@/lib/api/social'
import { Skeleton } from '@/components/ui/Skeleton'

export default function StreamingPage() {
  const [streams, setStreams] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [activeStream, setActiveStream] = useState<any>(null)
  const [chatOpen, setChatOpen] = useState(false)
  const [showSetup, setShowSetup] = useState(false)
  const [chatMsg, setChatMsg] = useState('')

  useEffect(() => {
    getActiveStreams({ page_size: 20 })
      .then(res => setStreams(res.data || []))
      .catch(() => setStreams([]))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="min-h-screen p-6" style={{ backgroundColor: '#090909' }}>
        <div className="max-w-[1400px] mx-auto">
          <Skeleton className="h-8 w-48 mb-6" />
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {Array.from({ length: 8 }).map((_, i) => <Skeleton key={i} className="h-48" />)}
          </div>
        </div>
      </div>
    )
  }

  if (activeStream) {
    return (
      <div className="min-h-screen flex flex-col" style={{ backgroundColor: '#090909' }}>
        <div className="flex-1 flex flex-col lg:flex-row">
          <div className="flex-1 flex flex-col">
            <div className="relative flex-1 flex items-center justify-center min-h-[400px]"
              style={{ backgroundColor: '#111111', borderBottom: '1px solid rgba(255,255,255,0.08)' }}
            >
              <svg width="48" height="48" viewBox="0 0 100 100" className="animate-spin" style={{ animationDuration: '10s' }}>
                <polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="rgba(255,255,255,0.06)" />
              </svg>
              <div className="absolute top-4 left-4 flex items-center gap-2 px-3 py-1.5 rounded-full text-[10px] font-semibold"
                style={{ backgroundColor: 'rgba(0,0,0,0.7)', color: '#EAEAEA' }}
              >
                <span className="w-2 h-2 rounded-full animate-pulse" style={{ backgroundColor: '#EAEAEA' }} />
                LIVE
                <span style={{ color: '#8F8F8F' }}>{(activeStream.viewer_count || activeStream.peak_viewers || 0).toLocaleString()} watching</span>
              </div>
              <div className="absolute bottom-4 left-4 right-4 flex items-center gap-3">
                <button className="px-4 py-2 rounded-lg text-[10px] font-semibold transition-all"
                  style={{ backgroundColor: 'rgba(255,255,255,0.1)', color: '#EAEAEA' }}
                  onClick={() => setActiveStream(null)}
                >
                  Back to Browse
                </button>
                <button className="px-4 py-2 rounded-lg text-[10px] font-semibold transition-all"
                  style={{ backgroundColor: 'rgba(255,255,255,0.06)', color: '#8F8F8F' }}
                >
                  Create Clip
                </button>
              </div>
            </div>

            <div className="p-4 border-b" style={{ borderColor: 'rgba(255,255,255,0.06)' }}>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full flex items-center justify-center text-sm font-bold"
                  style={{ backgroundColor: 'rgba(255,255,255,0.06)', color: '#8F8F8F' }}
                >
                  {activeStream.user_id?.charAt(0)?.toUpperCase() || 'S'}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-semibold" style={{ color: '#EAEAEA' }}>{activeStream.title || 'Live Stream'}</p>
                  <p className="text-[10px]" style={{ color: '#8F8F8F' }}>{activeStream.user_id || 'Streamer'}</p>
                </div>
              </div>
            </div>
          </div>

          <div className="lg:w-80 xl:w-96 flex flex-col border-t lg:border-t-0 lg:border-l"
            style={{ borderColor: 'rgba(255,255,255,0.06)', backgroundColor: '#090909' }}
          >
            <div className="flex items-center justify-between p-3 border-b" style={{ borderColor: 'rgba(255,255,255,0.06)' }}>
              <span className="text-xs font-semibold" style={{ color: '#EAEAEA' }}>Live Chat</span>
              <span className="text-[10px]" style={{ color: '#8F8F8F' }}>42 watching</span>
            </div>
            <div className="flex-1 overflow-y-auto p-3 space-y-3 min-h-[200px]">
              {[
                { user: 'SpeedFan', msg: 'Let\'s go!', role: '' },
                { user: 'PitCrew', msg: 'Nice racing line', role: 'mod' },
                { user: 'RacerPro', msg: 'What setup are you running?', role: 'rider' },
                { user: 'AeroNerd', msg: 'Telemetry looking clean', role: '' },
              ].map((m, i) => (
                <div key={i} className="text-xs">
                  <span className="font-semibold" style={{ color: '#EAEAEA' }}>{m.user} </span>
                  {m.role && (
                    <span className="text-[9px] px-1 py-0.5 rounded mr-1" style={{ backgroundColor: 'rgba(255,255,255,0.06)', color: '#8F8F8F' }}>
                      {m.role.toUpperCase()}
                    </span>
                  )}
                  <span style={{ color: '#8F8F8F' }}>{m.msg}</span>
                </div>
              ))}
            </div>
            <div className="p-3 border-t" style={{ borderColor: 'rgba(255,255,255,0.06)' }}>
              <div className="flex gap-2">
                <input type="text" value={chatMsg} onChange={e => setChatMsg(e.target.value)}
                  placeholder="Chat..."
                  className="flex-1 bg-transparent text-xs outline-none px-3 py-2 rounded-lg"
                  style={{ color: '#EAEAEA', border: '1px solid rgba(255,255,255,0.08)' }}
                />
                <button className="px-3 py-2 rounded-lg text-[10px] font-semibold transition-all"
                  style={{ backgroundColor: '#EAEAEA', color: '#090909' }}
                >
                  Send
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen" style={{ backgroundColor: '#090909' }}>
      <div className="max-w-[1400px] mx-auto px-4 sm:px-6 py-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-black tracking-tighter" style={{ color: '#EAEAEA' }}>Live</h1>
            <p className="text-xs mt-1" style={{ color: '#8F8F8F' }}>{streams.length} streams active</p>
          </div>
          <div className="flex gap-3">
            <button onClick={() => setShowSetup(!showSetup)}
              className="px-4 py-2 rounded-lg text-[11px] font-semibold transition-all"
              style={{ color: '#EAEAEA', border: '1px solid rgba(255,255,255,0.1)' }}
              onMouseEnter={e => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.06)'}
              onMouseLeave={e => e.currentTarget.style.backgroundColor = 'transparent'}
            >
              Stream Setup
            </button>
            <Link href="/create"
              className="px-4 py-2 rounded-lg text-[11px] font-semibold transition-all"
              style={{ backgroundColor: '#EAEAEA', color: '#090909' }}
              onMouseEnter={e => e.currentTarget.style.backgroundColor = '#fff'}
              onMouseLeave={e => e.currentTarget.style.backgroundColor = '#EAEAEA'}
            >
              Go Live
            </Link>
          </div>
        </div>

        {showSetup && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-8 rounded-2xl p-5"
            style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
          >
            <h3 className="text-sm font-semibold mb-4" style={{ color: '#EAEAEA' }}>Stream Setup</h3>
            <div className="space-y-3 text-xs">
              <div>
                <p className="mb-1" style={{ color: '#8F8F8F' }}>Stream Key</p>
                <div className="flex gap-2">
                  <code className="flex-1 px-3 py-2 rounded-lg font-mono text-[10px]"
                    style={{ backgroundColor: 'rgba(255,255,255,0.04)', color: '#8F8F8F', border: '1px solid rgba(255,255,255,0.06)' }}
                  >
                    ********-****-****-****-************
                  </code>
                  <button className="px-3 py-2 rounded-lg text-[10px] transition-all"
                    style={{ color: '#8F8F8F', border: '1px solid rgba(255,255,255,0.08)' }}
                    onMouseEnter={e => { e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.04)'; e.currentTarget.style.color = '#EAEAEA' }}
                    onMouseLeave={e => { e.currentTarget.style.backgroundColor = 'transparent'; e.currentTarget.style.color = '#8F8F8F' }}
                  >
                    Copy
                  </button>
                </div>
              </div>
              <div>
                <p className="mb-1" style={{ color: '#8F8F8F' }}>RTMP Ingest URL</p>
                <code className="block px-3 py-2 rounded-lg font-mono text-[10px]"
                  style={{ backgroundColor: 'rgba(255,255,255,0.04)', color: '#8F8F8F', border: '1px solid rgba(255,255,255,0.06)' }}
                >
                  rtmp://ingest.7963.app/live
                </code>
              </div>
              <p className="text-[10px]" style={{ color: 'rgba(255,255,255,0.2)' }}>
                Use OBS Studio or any RTMP-compatible software. Select &ldquo;Custom&rdquo; service and enter the URL and stream key above.
              </p>
            </div>
          </motion.div>
        )}

        {streams.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-24">
            <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1" className="mb-4">
              <polygon points="5 3 19 12 5 21 5 3" />
            </svg>
            <p className="text-sm" style={{ color: '#8F8F8F' }}>No live streams right now</p>
            <Link href="/create" className="text-xs mt-2 transition-colors" style={{ color: '#EAEAEA' }}>
              Start your own stream
            </Link>
          </div>
        ) : (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {streams.map((s, i) => (
              <motion.div
                key={s.id || s.stream_id || i}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.03 }}
                className="group cursor-pointer"
                onClick={() => setActiveStream(s)}
              >
                <div className="relative aspect-video rounded-2xl overflow-hidden transition-all duration-300"
                  style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
                  onMouseEnter={e => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.18)'; e.currentTarget.style.transform = 'scale(1.02)' }}
                  onMouseLeave={e => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.08)'; e.currentTarget.style.transform = 'scale(1)' }}
                >
                  {s.thumbnail_url && (
                    <img src={s.thumbnail_url} alt="" loading="lazy" className="w-full h-full object-cover" />
                  )}
                  <div className="absolute inset-0 flex items-center justify-center">
                    <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth="1.5">
                      <polygon points="5 3 19 12 5 21 5 3" fill="rgba(255,255,255,0.02)" />
                    </svg>
                  </div>
                  <div className="absolute top-3 left-3 flex items-center gap-1.5 px-2 py-1 rounded-full text-[9px] font-semibold"
                    style={{ backgroundColor: 'rgba(0,0,0,0.7)', color: '#EAEAEA' }}
                  >
                    <span className="w-1.5 h-1.5 rounded-full animate-pulse" style={{ backgroundColor: '#EAEAEA' }} />
                    LIVE
                  </div>
                  <div className="absolute bottom-3 right-3 px-2 py-1 rounded-full text-[9px] font-mono"
                    style={{ backgroundColor: 'rgba(0,0,0,0.6)', color: '#8F8F8F' }}
                  >
                    {(s.viewer_count || s.peak_viewers || 0).toLocaleString()}
                  </div>
                </div>
                <div className="mt-2 px-1">
                  <p className="text-sm font-semibold truncate" style={{ color: '#EAEAEA' }}>{s.title || 'Live Stream'}</p>
                  <p className="text-[10px] mt-0.5" style={{ color: '#8F8F8F' }}>{s.user_id || 'Streamer'}</p>
                  {s.category && (
                    <span className="text-[9px] px-1.5 py-0.5 rounded mt-1 inline-block"
                      style={{ backgroundColor: 'rgba(255,255,255,0.04)', color: 'rgba(255,255,255,0.3)' }}
                    >
                      {s.category}
                    </span>
                  )}
                </div>
              </motion.div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
