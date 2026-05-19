'use client'

import { useState, useEffect, useCallback } from 'react'
import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { useAuth } from '@/contexts/AuthContext'
import apiClient from '@/lib/api/client'

interface ContentItem {
  id: number
  title: string
  author_id?: number
  user_id?: number
  created_at: string
  type: string
  is_published?: boolean
  is_live?: boolean
  viewers?: number
  views?: number
  likes?: number
  thumbnail_url?: string
}

function StatCard({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="p-4 rounded-2xl transition-all hover:translate-y-[-2px]" style={{ backgroundColor: '#111', border: '1px solid rgba(255,255,255,0.08)' }}>
      <p className="text-2xl font-bold font-mono" style={{ color: '#EAEAEA' }}>{value}</p>
      <p className="text-xs mt-1" style={{ color: '#8F8F8F' }}>{label}</p>
    </div>
  )
}

export default function DashboardPage() {
  const { user, loading: authLoading } = useAuth()
  const router = useRouter()
  const [activeTab, setActiveTab] = useState<'posts' | 'videos' | 'streams'>('posts')
  const [items, setItems] = useState<ContentItem[]>([])
  const [stats, setStats] = useState({ posts: 0, videos: 0, streams: 0, total_views: 0, total_likes: 0 })
  const [loading, setLoading] = useState(true)
  const [deleting, setDeleting] = useState<number | null>(null)

  useEffect(() => {
    if (!authLoading && !user) router.push('/auth/login')
  }, [user, authLoading, router])

  const fetchUserBackendId = useCallback(async (): Promise<number | null> => {
    if (!user) return null
    try {
      const res = await apiClient.get('/api/v1/users/me')
      return res.data?.id || parseInt(user.uid || '0')
    } catch {
      return parseInt(user.uid || '0')
    }
  }, [user])

  const loadContent = useCallback(async () => {
    setLoading(true)
    try {
      const uid = await fetchUserBackendId()
      if (!uid) { setItems([]); return }

      const [itemsRes, statsRes] = await Promise.allSettled([
        apiClient.get(`/api/v1/${activeTab.slice(0, -1)}s/user/${uid}`),
        apiClient.get('/api/v1/admin/dashboard').catch(() => ({ data: { data: {} } })),
      ])

      const data = itemsRes.status === 'fulfilled' ? (itemsRes.value.data?.data || itemsRes.value.data || []) : []
      setItems(data)
    } catch { setItems([]) }
    finally { setLoading(false) }
  }, [activeTab, fetchUserBackendId])

  useEffect(() => {
    if (user) loadContent()
  }, [activeTab, user, loadContent])

  useEffect(() => {
    if (!user) return
    const fetchStats = async () => {
      try {
        const uid = await fetchUserBackendId()
        if (!uid) return
        const [postsRes, videosRes, streamsRes] = await Promise.allSettled([
          apiClient.get(`/api/v1/posts/user/${uid}`),
          apiClient.get(`/api/v1/videos/user/${uid}`),
          apiClient.get(`/api/v1/livestreams/user/${uid}`),
        ])
        const p = postsRes.status === 'fulfilled' ? (postsRes.value.data?.length || postsRes.value.data?.data?.length || 0) : 0
        const v = videosRes.status === 'fulfilled' ? (videosRes.value.data?.length || videosRes.value.data?.data?.length || 0) : 0
        const s = streamsRes.status === 'fulfilled' ? (streamsRes.value.data?.length || streamsRes.value.data?.data?.length || 0) : 0
        setStats(prev => ({ ...prev, posts: p, videos: v, streams: s }))
      } catch {}
    }
    fetchStats()
  }, [user, fetchUserBackendId])

  const handleDelete = async (id: number) => {
    if (!confirm('Delete this item? This cannot be undone.')) return
    setDeleting(id)
    try {
      const endpoints: Record<string, string> = {
        posts: `/api/v1/posts/${id}`,
        videos: `/api/v1/videos/${id}`,
        streams: `/api/v1/livestreams/${id}`,
      }
      await apiClient.delete(endpoints[activeTab])
      setItems(prev => prev.filter(i => i.id !== id))
      setStats(prev => ({ ...prev, [activeTab]: Math.max(0, prev[activeTab] - 1) }))
    } catch { alert('Failed to delete. You may not own this item.') }
    finally { setDeleting(null) }
  }

  if (authLoading || !user) return null

  const tabs = [
    { key: 'posts' as const, label: 'Posts', count: stats.posts },
    { key: 'videos' as const, label: 'Videos', count: stats.videos },
    { key: 'streams' as const, label: 'Live Streams', count: stats.streams },
  ]

  return (
    <div style={{ backgroundColor: '#090909', minHeight: '100vh', paddingTop: 96, paddingBottom: 40 }}>
      <div className="max-w-[1200px] mx-auto px-4 sm:px-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-bold" style={{ color: '#EAEAEA' }}>My Content</h1>
            <p className="text-sm mt-1" style={{ color: '#8F8F8F' }}>Manage your posts, videos, and live streams</p>
          </div>
          <div className="flex items-center gap-3">
            <Link href="/create"
              className="px-5 py-2.5 rounded-full text-sm font-medium transition-all"
              style={{ backgroundColor: '#EAEAEA', color: '#090909' }}
              onMouseEnter={e => e.currentTarget.style.backgroundColor = '#fff'}
              onMouseLeave={e => e.currentTarget.style.backgroundColor = '#EAEAEA'}
            >
              + Create New
            </Link>
          </div>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-8">
          <StatCard label="Posts" value={stats.posts} />
          <StatCard label="Videos" value={stats.videos} />
          <StatCard label="Live Streams" value={stats.streams} />
          <StatCard label="Total Views" value={items.reduce((s, i) => s + (i.views || 0), 0)} />
        </div>

        {/* Tabs */}
        <div className="flex gap-1 mb-6 p-1 rounded-xl" style={{ backgroundColor: '#111', border: '1px solid rgba(255,255,255,0.08)' }}>
          {tabs.map(tab => (
            <button key={tab.key} onClick={() => setActiveTab(tab.key)}
              className="flex-1 py-2.5 px-4 rounded-lg text-sm font-medium transition-all"
              style={{
                backgroundColor: activeTab === tab.key ? '#222' : 'transparent',
                color: activeTab === tab.key ? '#EAEAEA' : '#8F8F8F',
              }}
            >
              {tab.label}
              <span className="ml-1.5 text-xs opacity-60">({tab.count})</span>
            </button>
          ))}
        </div>

        {/* Content List */}
        <div className="space-y-3">
          {loading ? (
            Array.from({ length: 5 }).map((_, i) => (
              <div key={i} className="p-5 rounded-2xl animate-pulse" style={{ backgroundColor: '#111', border: '1px solid rgba(255,255,255,0.08)' }}>
                <div className="h-4 w-3/4 rounded" style={{ backgroundColor: '#222' }} />
                <div className="h-3 w-1/4 rounded mt-3" style={{ backgroundColor: '#222' }} />
              </div>
            ))
          ) : items.length === 0 ? (
            <div className="p-16 text-center rounded-2xl" style={{ backgroundColor: '#111', border: '1px solid rgba(255,255,255,0.08)' }}>
              <div className="w-16 h-16 mx-auto mb-4 rounded-full flex items-center justify-center" style={{ backgroundColor: 'rgba(255,255,255,0.04)' }}>
                <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5">
                  {activeTab === 'streams' ? (
                    <><rect x="2" y="6" width="20" height="12" rx="2" /><line x1="6" y1="12" x2="6" y2="12" /></>
                  ) : activeTab === 'videos' ? (
                    <><polygon points="23 7 16 12 23 17 23 7" /><rect x="1" y="5" width="15" height="14" rx="2" ry="2" /></>
                  ) : (
                    <><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z" /><polyline points="14 2 14 8 20 8" /><line x1="16" y1="13" x2="8" y2="13" /><line x1="16" y1="17" x2="8" y2="17" /></>
                  )}
                </svg>
              </div>
              <p className="text-lg font-medium" style={{ color: '#8F8F8F' }}>No {activeTab} yet</p>
              <p className="text-sm mt-1" style={{ color: '#666' }}>Create your first {activeTab.slice(0, -1)} to see it here</p>
              <Link href="/create"
                className="inline-block mt-5 px-6 py-2.5 rounded-full text-sm font-medium transition-all"
                style={{ backgroundColor: '#EAEAEA', color: '#090909' }}
                onMouseEnter={e => e.currentTarget.style.backgroundColor = '#fff'}
                onMouseLeave={e => e.currentTarget.style.backgroundColor = '#EAEAEA'}
              >
                Create {activeTab.slice(0, -1)}
              </Link>
            </div>
          ) : (
            items.map((item, idx) => (
              <div key={item.id || idx} className="p-4 rounded-2xl flex items-center justify-between transition-all hover:translate-y-[-1px]"
                style={{ backgroundColor: '#111', border: '1px solid rgba(255,255,255,0.08)' }}
              >
                <div className="flex items-center gap-4 flex-1 min-w-0">
                  {item.thumbnail_url && (
                    <div className="w-14 h-14 rounded-xl overflow-hidden shrink-0" style={{ backgroundColor: '#1a1a1a' }}>
                      <img src={item.thumbnail_url} alt="" className="w-full h-full object-cover" />
                    </div>
                  )}
                  <div className="min-w-0 flex-1">
                    <h3 className="text-sm font-medium truncate" style={{ color: '#EAEAEA' }}>{item.title || `Untitled ${activeTab.slice(0, -1)}`}</h3>
                    <div className="flex items-center gap-3 mt-1.5">
                      <span className="text-xs" style={{ color: '#8F8F8F' }}>
                        {new Date(item.created_at).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}
                      </span>
                      {item.is_live !== undefined && (
                        <span className={`text-[10px] px-2 py-0.5 rounded-full font-medium ${
                          item.is_live ? 'bg-red-500/15 text-red-400' : 'bg-white/5 text-white/30'
                        }`}>
                          {item.is_live ? '● LIVE' : 'Ended'}
                        </span>
                      )}
                      {item.views !== undefined && (
                        <span className="text-xs" style={{ color: '#8F8F8F' }}>{item.views.toLocaleString()} views</span>
                      )}
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-2 shrink-0 ml-4">
                  <Link href={`/${activeTab.slice(0, -1) || 'post'}/${item.id}`}
                    className="px-3.5 py-1.5 rounded-lg text-xs font-medium transition-all"
                    style={{ color: '#8F8F8F', border: '1px solid rgba(255,255,255,0.08)' }}
                    onMouseEnter={e => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.2)'; e.currentTarget.style.color = '#EAEAEA' }}
                    onMouseLeave={e => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.08)'; e.currentTarget.style.color = '#8F8F8F' }}
                  >
                    View
                  </Link>
                  <button onClick={() => handleDelete(item.id)} disabled={deleting === item.id}
                    className="px-3.5 py-1.5 rounded-lg text-xs font-medium transition-all"
                    style={{ color: '#ff4444', border: '1px solid rgba(255,68,68,0.2)' }}
                    onMouseEnter={e => { e.currentTarget.style.backgroundColor = 'rgba(255,68,68,0.08)' }}
                    onMouseLeave={e => { e.currentTarget.style.backgroundColor = 'transparent' }}
                  >
                    {deleting === item.id ? 'Deleting...' : 'Delete'}
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  )
}
