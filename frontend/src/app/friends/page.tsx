'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { useAuth } from '@/contexts/AuthContext'
import apiClient from '@/lib/api/client'

interface Person {
  id: string
  name: string
  username: string
  avatar?: string
  bio?: string
  is_following?: boolean
  mutual_follows?: number
}

type Tab = 'followers' | 'following' | 'suggestions'

function Skeleton({ className = '' }: { className?: string }) {
  return <div className={`animate-pulse rounded-2xl bg-white/[0.04] ${className}`} />
}

function PersonSkeleton() {
  return (
    <div className="bg-[#111111] border border-white/[0.08] rounded-2xl p-4 flex items-center gap-4">
      <Skeleton className="w-12 h-12 rounded-full" />
      <div className="flex-1">
        <Skeleton className="h-4 w-32 mb-1" />
        <Skeleton className="h-3 w-20 mb-2" />
        <Skeleton className="h-3 w-48" />
      </div>
      <Skeleton className="w-20 h-8 rounded-lg" />
    </div>
  )
}

export default function FriendsPage() {
  const { user } = useAuth()
  const userId = user?.uid

  const [activeTab, setActiveTab] = useState<Tab>('followers')
  const [followers, setFollowers] = useState<Person[]>([])
  const [following, setFollowing] = useState<Person[]>([])
  const [suggestions, setSuggestions] = useState<Person[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [search, setSearch] = useState('')

  const fetchTabData = async () => {
    if (!userId) return
    setLoading(true)
    setError(null)
    try {
      if (activeTab === 'followers') {
        const { data } = await apiClient.get(`/api/v1/social/followers/${userId}`)
        setFollowers(data.data || [])
      } else if (activeTab === 'following') {
        const { data } = await apiClient.get(`/api/v1/social/following/${userId}`)
        setFollowing(data.data || [])
      } else {
        const { data } = await apiClient.get(`/api/v1/social/follow/suggestions/${userId}`)
        setSuggestions(data.data || [])
      }
    } catch {
      setError(`Failed to load ${activeTab}`)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchTabData() }, [activeTab, userId])

  const handleFollow = async (targetId: string, isFollowing: boolean) => {
    try {
      if (isFollowing) {
        await apiClient.delete(`/api/v1/social/follow/${targetId}`)
      } else {
        await apiClient.post(`/api/v1/social/follow/${targetId}`)
      }
      fetchTabData()
    } catch { /* ignore */ }
  }

  const tabs: { key: Tab; label: string }[] = [
    { key: 'followers', label: 'Followers' },
    { key: 'following', label: 'Following' },
    { key: 'suggestions', label: 'Suggestions' },
  ]

  const currentList = activeTab === 'followers' ? followers : activeTab === 'following' ? following : suggestions
  const filteredList = currentList.filter(p =>
    !search || p.name?.toLowerCase().includes(search.toLowerCase()) || p.username?.toLowerCase().includes(search.toLowerCase())
  )

  return (
    <div className="min-h-screen bg-[#090909] pt-24 pb-16">
      <div className="max-w-3xl mx-auto px-4 sm:px-8">
        <h1 className="text-2xl font-semibold text-[#EAEAEA] mb-6">Friends</h1>

        <div className="flex gap-1 mb-6 p-1 rounded-xl bg-[#111] border border-white/[0.08]">
          {tabs.map(t => (
            <button
              key={t.key}
              onClick={() => setActiveTab(t.key)}
              className={`flex-1 px-4 py-2.5 rounded-lg text-sm font-medium transition-all ${
                activeTab === t.key ? 'bg-[#222] text-[#EAEAEA]' : 'text-[#8F8F8F] hover:text-[#EAEAEA]'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>

        <div className="relative mb-6">
          <svg className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-[#8F8F8F]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="11" cy="11" r="8" /><line x1="21" y1="21" x2="16.65" y2="16.65" />
          </svg>
          <input
            type="text"
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search..."
            className="w-full pl-10 pr-4 py-2.5 bg-[#111111] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm placeholder-[#8F8F8F] focus:outline-none focus:border-white/20"
          />
        </div>

        <motion.div key={activeTab} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.15 }}>
          {loading ? (
            <div className="space-y-3">
              {[1, 2, 3, 4, 5].map(i => <PersonSkeleton key={i} />)}
            </div>
          ) : error ? (
            <div className="flex flex-col items-center justify-center py-20 text-center">
              <div className="w-16 h-16 rounded-full bg-red-400/10 flex items-center justify-center mb-4">
                <svg className="w-8 h-8 text-red-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <circle cx="12" cy="12" r="10" /><line x1="12" y1="8" x2="12" y2="12" /><line x1="12" y1="16" x2="12.01" y2="16" />
                </svg>
              </div>
              <p className="text-[#8F8F8F] text-sm mb-4">{error}</p>
              <button onClick={fetchTabData} className="px-5 py-2 text-xs font-semibold uppercase tracking-wider bg-white/[0.06] hover:bg-white/[0.1] border border-white/10 rounded-lg text-[#EAEAEA] transition-all">Retry</button>
            </div>
          ) : filteredList.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-20 text-center">
              <span className="text-4xl mb-4">👥</span>
              <p className="text-[#EAEAEA] font-semibold mb-1">
                {search ? 'No results found' : activeTab === 'suggestions' ? 'No suggestions' : 'Nothing here yet'}
              </p>
              <p className="text-[#8F8F8F] text-sm">
                {search ? 'Try a different search' : activeTab === 'suggestions' ? 'Follow more people to get suggestions' : ''}
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              {filteredList.map(p => (
                <div key={p.id} className="bg-[#111111] border border-white/[0.08] rounded-2xl p-4 flex items-center gap-4">
                  <div className="w-12 h-12 rounded-full bg-white/[0.06] flex items-center justify-center text-lg shrink-0 overflow-hidden">
                    {p.avatar ? <img src={p.avatar} alt="" className="w-full h-full object-cover" /> : p.name?.charAt(0)?.toUpperCase() || '?'}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <p className="text-sm font-medium text-[#EAEAEA]">{p.name}</p>
                      {p.mutual_follows !== undefined && p.mutual_follows > 0 && (
                        <span className="text-[10px] text-[#8F8F8F] bg-white/[0.04] px-2 py-0.5 rounded-full">{p.mutual_follows} mutual</span>
                      )}
                    </div>
                    <p className="text-xs text-[#8F8F8F] mt-0.5">@{p.username}</p>
                    {p.bio && <p className="text-xs text-[#8F8F8F]/60 mt-1 line-clamp-1">{p.bio}</p>}
                  </div>
                  {activeTab !== 'suggestions' && (
                    <button
                      onClick={() => handleFollow(p.id, p.is_following || false)}
                      className={`px-4 py-2 text-xs font-semibold uppercase tracking-wider rounded-lg transition-all ${
                        p.is_following
                          ? 'bg-white/[0.06] border border-white/10 text-[#8F8F8F]'
                          : 'bg-[#EAEAEA] text-[#090909] hover:bg-white'
                      }`}
                    >
                      {p.is_following ? 'Following' : 'Follow'}
                    </button>
                  )}
                  {activeTab === 'suggestions' && (
                    <button
                      onClick={() => handleFollow(p.id, false)}
                      className="px-4 py-2 text-xs font-semibold uppercase tracking-wider rounded-lg bg-[#EAEAEA] text-[#090909] hover:bg-white transition-all"
                    >
                      Follow
                    </button>
                  )}
                </div>
              ))}
            </div>
          )}
        </motion.div>
      </div>
    </div>
  )
}
