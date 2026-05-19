'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import apiClient from '@/lib/api/client'

interface Community {
  id: string
  name: string
  description: string
  member_count: number
  cover_image?: string
  avatar?: string
  category: string
}

const CATEGORIES = ['All', 'Riders', 'Mechanics', 'Teams', 'Fans', 'Custom Builds']

function Skeleton({ className = '' }: { className?: string }) {
  return <div className={`animate-pulse rounded-2xl bg-white/[0.04] ${className}`} />
}

function CommunityCardSkeleton() {
  return (
    <div className="bg-[#111111] border border-white/[0.08] rounded-3xl overflow-hidden">
      <Skeleton className="h-32 w-full rounded-none" />
      <div className="p-5">
        <div className="flex items-center gap-3 mb-3">
          <Skeleton className="w-12 h-12 rounded-full" />
          <div>
            <Skeleton className="h-4 w-32 mb-1" />
            <Skeleton className="h-3 w-20" />
          </div>
        </div>
        <Skeleton className="h-3 w-full mb-2" />
        <Skeleton className="h-3 w-3/4" />
      </div>
    </div>
  )
}

export default function CommunityPage() {
  const [communities, setCommunities] = useState<Community[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('All')

  const fetchCommunities = async () => {
    setLoading(true)
    setError(null)
    try {
      const params: Record<string, string> = {}
      if (category !== 'All') params.category = category.toLowerCase()
      if (search) params.query = search
      const { data } = await apiClient.get('/api/v1/social/communities', { params })
      setCommunities(data.data || [])
    } catch {
      setError('Failed to load communities')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchCommunities()
  }, [category])

  useEffect(() => {
    const timer = setTimeout(() => fetchCommunities(), 300)
    return () => clearTimeout(timer)
  }, [search])

  return (
    <div className="min-h-screen bg-[#090909] pt-24 pb-16">
      <div className="max-w-7xl mx-auto px-4 sm:px-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-semibold text-[#EAEAEA]">Communities</h1>
            <p className="text-sm text-[#8F8F8F] mt-1">Connect with like-minded people</p>
          </div>
          <button className="px-5 py-2.5 text-xs font-semibold uppercase tracking-wider rounded-xl bg-[#EAEAEA] text-[#090909] hover:bg-white transition-all">
            Create Community
          </button>
        </div>

        <div className="flex flex-col sm:flex-row gap-4 mb-8">
          <div className="relative flex-1">
            <svg className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-[#8F8F8F]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="11" cy="11" r="8" /><line x1="21" y1="21" x2="16.65" y2="16.65" />
            </svg>
            <input
              type="text"
              value={search}
              onChange={e => setSearch(e.target.value)}
              placeholder="Search communities..."
              className="w-full pl-10 pr-4 py-2.5 bg-[#111111] border border-white/[0.08] rounded-xl text-[#EAEAEA] text-sm placeholder-[#8F8F8F] focus:outline-none focus:border-white/20"
            />
          </div>
        </div>

        <div className="flex gap-2 mb-8 overflow-x-auto pb-2">
          {CATEGORIES.map(cat => (
            <button
              key={cat}
              onClick={() => setCategory(cat)}
              className={`px-4 py-2 rounded-lg text-xs font-semibold uppercase tracking-wider whitespace-nowrap transition-all ${
                category === cat
                  ? 'bg-[#EAEAEA] text-[#090909]'
                  : 'bg-[#111111] border border-white/[0.08] text-[#8F8F8F] hover:text-[#EAEAEA]'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>

        {loading ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {[1, 2, 3, 4, 5, 6].map(i => <CommunityCardSkeleton key={i} />)}
          </div>
        ) : error ? (
          <div className="flex flex-col items-center justify-center py-20 text-center">
            <div className="w-16 h-16 rounded-full bg-red-400/10 flex items-center justify-center mb-4">
              <svg className="w-8 h-8 text-red-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <circle cx="12" cy="12" r="10" /><line x1="12" y1="8" x2="12" y2="12" /><line x1="12" y1="16" x2="12.01" y2="16" />
              </svg>
            </div>
            <p className="text-[#8F8F8F] text-sm mb-4">{error}</p>
            <button onClick={fetchCommunities} className="px-5 py-2 text-xs font-semibold uppercase tracking-wider bg-white/[0.06] hover:bg-white/[0.1] border border-white/10 rounded-lg text-[#EAEAEA] transition-all">Retry</button>
          </div>
        ) : communities.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-20 text-center">
            <span className="text-4xl mb-4">🏘️</span>
            <p className="text-[#EAEAEA] font-semibold mb-1">No communities yet</p>
            <p className="text-[#8F8F8F] text-sm">Be the first to create a community</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {communities.map((c, i) => (
              <motion.a
                key={c.id}
                href={`/community/${c.id}`}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.05 }}
                className="bg-[#111111] border border-white/[0.08] rounded-3xl overflow-hidden hover:border-white/20 transition-all group"
              >
                <div className="h-32 bg-white/[0.03] overflow-hidden">
                  {c.cover_image ? (
                    <img src={c.cover_image} alt="" className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" />
                  ) : (
                    <div className="w-full h-full flex items-center justify-center text-3xl text-white/[0.06]">🏁</div>
                  )}
                </div>
                <div className="p-5">
                  <div className="flex items-center gap-3 mb-3">
                    <div className="w-12 h-12 rounded-full bg-white/[0.06] flex items-center justify-center text-lg shrink-0 overflow-hidden">
                      {c.avatar ? <img src={c.avatar} alt="" className="w-full h-full object-cover" /> : '👥'}
                    </div>
                    <div className="min-w-0">
                      <h3 className="text-sm font-semibold text-[#EAEAEA] truncate">{c.name}</h3>
                      <p className="text-xs text-[#8F8F8F]">{c.member_count} members</p>
                    </div>
                  </div>
                  <p className="text-xs text-[#8F8F8F] line-clamp-2">{c.description}</p>
                </div>
              </motion.a>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
