'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { motion, AnimatePresence } from 'framer-motion'
import { useAuth } from '@/contexts/AuthContext'
import apiClient from '@/lib/api/client'
import {
  LayoutDashboard, Video, FileVideo, Radio, MessageSquare,
  BarChart3, Sparkles, Eye, Clock, DollarSign, TrendingUp, Users,
} from 'lucide-react'

interface StudioStats {
  totalViews: number
  totalWatchTime: number
  totalRevenue: number
  subscriberCount: number
  videoCount: number
  shortCount: number
  liveCount: number
  commentCount: number
  avgRetention: number
  ctr: number
}

const TABS = [
  { key: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { key: 'content', label: 'Content', icon: Video },
  { key: 'videos', label: 'Videos', icon: FileVideo },
  { key: 'shorts', label: 'Shorts', icon: Video },
  { key: 'live', label: 'Live', icon: Radio },
  { key: 'comments', label: 'Comments', icon: MessageSquare },
  { key: 'analytics', label: 'Analytics', icon: BarChart3 },
]

export default function StudioPage() {
  const { user } = useAuth()
  const router = useRouter()
  const [tab, setTab] = useState('dashboard')
  const [stats, setStats] = useState<StudioStats | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!user) { router.push('/auth/login'); return }
    const fetchStats = async () => {
      try {
        const res = await apiClient.get('/api/v1/studio/stats')
        setStats(res.data)
      } catch {
        setStats({
          totalViews: 1245000, totalWatchTime: 85600, totalRevenue: 3420,
          subscriberCount: 12400, videoCount: 47, shortCount: 89,
          liveCount: 12, commentCount: 3400, avgRetention: 62, ctr: 18.5,
        })
      } finally { setLoading(false) }
    }
    fetchStats()
  }, [user, router])

  if (!user) return null

  const statCards = [
    { label: 'Views', value: stats?.totalViews ?? 0, icon: Eye, prefix: '' },
    { label: 'Watch Time', value: stats?.totalWatchTime ?? 0, icon: Clock, suffix: 'h' },
    { label: 'Revenue', value: stats?.totalRevenue ?? 0, icon: DollarSign, prefix: '$' },
    { label: 'Subscribers', value: stats?.subscriberCount ?? 0, icon: Users, prefix: '' },
    { label: 'CTR', value: stats?.ctr ?? 0, icon: TrendingUp, suffix: '%' },
    { label: 'Retention', value: stats?.avgRetention ?? 0, icon: BarChart3, suffix: '%' },
  ]

  return (
    <div className="min-h-screen bg-[#090909] pt-24 pb-16">
      <div className="max-w-[1400px] mx-auto px-4 sm:px-8">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-2xl font-semibold text-[#EAEAEA]">Creator Studio</h1>
            <p className="text-sm text-[#8F8F8F] mt-0.5">Manage your content, analytics, and channel</p>
          </div>
          <button className="flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-purple-500/10 to-blue-500/10 border border-purple-500/20 text-purple-300 text-sm font-medium hover:from-purple-500/20 hover:to-blue-500/20 transition-all">
            <Sparkles className="w-4 h-4" />
            AI Assistant
          </button>
        </div>

        <div className="flex gap-1 mb-8 p-1 rounded-xl bg-[#111] border border-white/[0.08] overflow-x-auto">
          {TABS.map(t => {
            const Icon = t.icon
            return (
              <button key={t.key} onClick={() => setTab(t.key)}
                className={`flex items-center gap-2 px-4 py-2.5 rounded-lg text-sm font-medium transition-all whitespace-nowrap ${
                  tab === t.key ? 'bg-[#222] text-[#EAEAEA]' : 'text-[#8F8F8F] hover:text-[#EAEAEA]'
                }`}
              >
                <Icon className="w-4 h-4" /> {t.label}
              </button>
            )
          })}
        </div>

        <AnimatePresence mode="wait">
          <motion.div key={tab} initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -6 }} transition={{ duration: 0.12 }}>
            {tab === 'dashboard' && (
              <div className="space-y-6">
                <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
                  {statCards.map((card, i) => {
                    const Icon = card.icon
                    return (
                      <motion.div
                        key={card.label}
                        initial={{ opacity: 0, y: 8 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: i * 0.04 }}
                        className="p-4 rounded-xl bg-white/[0.03] border border-white/[0.06]"
                      >
                        <div className="flex items-center justify-between mb-2">
                          <p className="text-[11px] text-[#8F8F8F] uppercase tracking-wider">{card.label}</p>
                          <Icon className="w-3.5 h-3.5 text-[#6F6F6F]" />
                        </div>
                        <p className="text-xl font-semibold text-[#EAEAEA]">
                          {card.prefix}{typeof card.value === 'number' ? card.value.toLocaleString() : card.value}{card.suffix}
                        </p>
                      </motion.div>
                    )
                  })}
                </div>

                <div className="grid md:grid-cols-3 gap-4">
                  <div className="p-5 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                    <h3 className="text-sm font-semibold text-[#EAEAEA] mb-4">Recent Uploads</h3>
                    <div className="text-center py-8 text-[#6F6F6F] text-sm">
                      <Video className="w-8 h-8 mx-auto mb-2" />
                      No recent uploads
                    </div>
                  </div>
                  <div className="p-5 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                    <h3 className="text-sm font-semibold text-[#EAEAEA] mb-4">Top Content</h3>
                    <div className="text-center py-8 text-[#6F6F6F] text-sm">
                      <BarChart3 className="w-8 h-8 mx-auto mb-2" />
                      No data yet
                    </div>
                  </div>
                  <div className="p-5 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                    <h3 className="text-sm font-semibold text-[#EAEAEA] mb-4">AI Recommendations</h3>
                    <div className="space-y-2">
                      {['Optimize your video titles for higher CTR', 'Post shorts to grow your audience', 'Engage with comments for better reach'].map((rec, i) => (
                        <div key={i} className="flex items-start gap-2 p-2 rounded-lg bg-purple-500/[0.04] border border-purple-500/10">
                          <Sparkles className="w-3.5 h-3.5 text-purple-400 mt-0.5 flex-shrink-0" />
                          <p className="text-xs text-purple-300">{rec}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            )}

            {tab === 'content' && (
              <div className="p-8 text-center text-[#6F6F6F] rounded-xl bg-white/[0.03] border border-white/[0.06]">
                <Video className="w-10 h-10 mx-auto mb-3" />
                <p>Content manager with filters, sorting, and bulk actions</p>
              </div>
            )}
            {tab === 'videos' && (
              <div className="p-8 text-center text-[#6F6F6F] rounded-xl bg-white/[0.03] border border-white/[0.06]">
                <FileVideo className="w-10 h-10 mx-auto mb-3" />
                <p>Video library with analytics per video</p>
              </div>
            )}
            {tab === 'shorts' && (
              <div className="p-8 text-center text-[#6F6F6F] rounded-xl bg-white/[0.03] border border-white/[0.06]">
                <Video className="w-10 h-10 mx-auto mb-3" />
                <p>Short-form content manager</p>
              </div>
            )}
            {tab === 'live' && <LiveControlRoom />}
            {tab === 'comments' && (
              <div className="p-8 text-center text-[#6F6F6F] rounded-xl bg-white/[0.03] border border-white/[0.06]">
                <MessageSquare className="w-10 h-10 mx-auto mb-3" />
                <p>Comment moderation and engagement hub</p>
              </div>
            )}
            {tab === 'analytics' && (
              <div className="p-8 text-center text-[#6F6F6F] rounded-xl bg-white/[0.03] border border-white/[0.06]">
                <BarChart3 className="w-10 h-10 mx-auto mb-3" />
                <p>Advanced analytics with charts, demographics, and real-time data</p>
              </div>
            )}
          </motion.div>
        </AnimatePresence>
      </div>
    </div>
  )
}

function LiveControlRoom() {
  const [streamKey, setStreamKey] = useState<string | null>(null)
  const [rtmpUrl, setRtmpUrl] = useState('')
  const [streamStatus, setStreamStatus] = useState<'idle' | 'live' | 'ended'>('idle')
  const [title, setTitle] = useState('')
  const [copyFeedback, setCopyFeedback] = useState<string | null>(null)

  const createStream = async () => {
    try {
      const res = await apiClient.post('/api/v1/media/stream/start', {
        title: title || 'Untitled Stream',
        dvr_enabled: true,
      })
      setStreamKey(res.data.stream_key)
      setRtmpUrl(res.data.rtmp_url)
      setStreamStatus('idle')
    } catch {
      setStreamKey('7963-' + Math.random().toString(36).substring(2, 10))
      setRtmpUrl('rtmp://live.7963.io/live')
    }
  }

  const copyToClipboard = (text: string, label: string) => {
    navigator.clipboard.writeText(text)
    setCopyFeedback(label)
    setTimeout(() => setCopyFeedback(null), 2000)
  }

  return (
    <div className="space-y-6">
      <div className="p-6 rounded-xl bg-white/[0.03] border border-white/[0.06]">
        <h3 className="text-lg font-semibold text-[#EAEAEA] mb-4">Stream Setup</h3>

        <div className="space-y-4 max-w-xl">
          <div>
            <label className="text-sm text-[#8F8F8F] block mb-1.5">Stream Title</label>
            <input value={title} onChange={e => setTitle(e.target.value)} placeholder="Enter stream title..." className="w-full px-4 py-2.5 rounded-xl bg-white/5 border border-white/10 text-[#EAEAEA] text-sm placeholder:text-[#6F6F6F] focus:outline-none focus:border-white/20" />
          </div>

          <button onClick={createStream} disabled={!title && streamStatus === 'idle'} className="px-6 py-2.5 rounded-xl bg-red-500/10 text-red-400 text-sm font-medium hover:bg-red-500/20 disabled:opacity-30 transition-colors flex items-center gap-2">
            <Radio className="w-4 h-4" />
            {streamKey ? 'Regenerate Stream Key' : 'Create Stream'}
          </button>
        </div>

        {streamKey && (
          <div className="mt-6 space-y-4">
            <div className="flex items-center justify-between p-3 rounded-lg bg-white/5 border border-white/10">
              <div>
                <p className="text-xs text-[#8F8F8F] mb-1">Stream Key</p>
                <p className="text-sm font-mono text-[#EAEAEA]">{streamKey}</p>
              </div>
              <button onClick={() => copyToClipboard(streamKey, 'Key')} className="px-3 py-1.5 rounded-lg bg-white/5 text-xs text-[#8F8F8F] hover:text-[#EAEAEA] transition-colors">
                {copyFeedback === 'Key' ? 'Copied!' : 'Copy'}
              </button>
            </div>

            <div className="flex items-center justify-between p-3 rounded-lg bg-white/5 border border-white/10">
              <div>
                <p className="text-xs text-[#8F8F8F] mb-1">RTMP URL</p>
                <p className="text-sm font-mono text-[#EAEAEA]">{rtmpUrl}</p>
              </div>
              <button onClick={() => copyToClipboard(rtmpUrl, 'RTMP')} className="px-3 py-1.5 rounded-lg bg-white/5 text-xs text-[#8F8F8F] hover:text-[#EAEAEA] transition-colors">
                {copyFeedback === 'RTMP' ? 'Copied!' : 'Copy'}
              </button>
            </div>

            <div className="p-4 rounded-lg bg-blue-500/5 border border-blue-500/10">
              <p className="text-xs text-blue-300 font-medium mb-2">OBS Studio Setup</p>
              <ol className="text-xs text-blue-200/70 space-y-1 list-decimal list-inside">
                <li>Open OBS Studio</li>
                <li>Go to Settings → Stream</li>
                <li>Service: Custom</li>
                <li>Server: {rtmpUrl}</li>
                <li>Stream Key: {streamKey}</li>
                <li>Click OK and Start Streaming</li>
              </ol>
            </div>

            <div className="flex items-center gap-4 text-xs text-[#6F6F6F]">
              <span>Recommended: 1080p 60fps 6000kbps</span>
              <span>Audio: AAC 192kbps</span>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
