'use client'

import { useState, useEffect } from 'react'
import { useParams } from 'next/navigation'
import { motion } from 'framer-motion'
import { useAuth } from '@/contexts/AuthContext'
import apiClient from '@/lib/api/client'

interface CommunityDetail {
  id: string
  name: string
  description: string
  member_count: number
  cover_image?: string
  avatar?: string
  category: string
  is_member: boolean
  rules?: string[]
  created_at: string
}

interface Post {
  id: string
  author: { id: string; name: string; avatar?: string }
  content: string
  media?: string[]
  like_count: number
  comment_count: number
  created_at: string
}

interface Member {
  id: string
  name: string
  username: string
  avatar?: string
  role: string
}

type Tab = 'posts' | 'members' | 'about'

function Skeleton({ className = '' }: { className?: string }) {
  return <div className={`animate-pulse rounded-xl bg-white/[0.04] ${className}`} />
}

export default function CommunityDetailPage() {
  const params = useParams()
  const id = params?.id as string
  const { user } = useAuth()

  const [community, setCommunity] = useState<CommunityDetail | null>(null)
  const [posts, setPosts] = useState<Post[]>([])
  const [members, setMembers] = useState<Member[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState<Tab>('posts')
  const [newPostContent, setNewPostContent] = useState('')
  const [submittingPost, setSubmittingPost] = useState(false)

  const fetchCommunity = async () => {
    if (!id) return
    setLoading(true)
    setError(null)
    try {
      const { data } = await apiClient.get(`/api/v1/social/communities/${id}`)
      setCommunity(data.data)
    } catch {
      setError('Failed to load community')
    } finally {
      setLoading(false)
    }
  }

  const fetchPosts = async () => {
    if (!id) return
    try {
      const { data } = await apiClient.get(`/api/v1/social/communities/${id}/posts`)
      setPosts(data.data || [])
    } catch { /* ignore */ }
  }

  const fetchMembers = async () => {
    if (!id) return
    try {
      const { data } = await apiClient.get(`/api/v1/social/communities/${id}/members`)
      setMembers(data.data || [])
    } catch { /* ignore */ }
  }

  useEffect(() => { fetchCommunity() }, [id])
  useEffect(() => { if (activeTab === 'posts') fetchPosts() }, [activeTab, id])
  useEffect(() => { if (activeTab === 'members') fetchMembers() }, [activeTab, id])

  const handleJoin = async () => {
    if (!id || !user) return
    try {
      await apiClient.post(`/api/v1/social/communities/${id}/join`)
      fetchCommunity()
    } catch { /* ignore */ }
  }

  const handleCreatePost = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!id || !newPostContent.trim()) return
    setSubmittingPost(true)
    try {
      await apiClient.post(`/api/v1/social/communities/${id}/posts`, { content: newPostContent })
      setNewPostContent('')
      fetchPosts()
    } catch { /* ignore */ } finally {
      setSubmittingPost(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-[#090909] pt-24 pb-16">
        <div className="max-w-4xl mx-auto px-4 sm:px-8">
          <Skeleton className="h-48 w-full rounded-2xl mb-6" />
          <div className="flex items-center gap-4 mb-8">
            <Skeleton className="w-20 h-20 rounded-full" />
            <div>
              <Skeleton className="h-6 w-48 mb-2" />
              <Skeleton className="h-4 w-32" />
            </div>
          </div>
        </div>
      </div>
    )
  }

  if (error || !community) {
    return (
      <div className="min-h-screen bg-[#090909] pt-24 pb-16 flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 rounded-full bg-red-400/10 flex items-center justify-center mb-4 mx-auto">
            <svg className="w-8 h-8 text-red-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="12" cy="12" r="10" /><line x1="12" y1="8" x2="12" y2="12" /><line x1="12" y1="16" x2="12.01" y2="16" />
            </svg>
          </div>
          <p className="text-[#8F8F8F] text-sm mb-4">{error || 'Community not found'}</p>
          <button onClick={fetchCommunity} className="px-5 py-2 text-xs font-semibold uppercase tracking-wider bg-white/[0.06] hover:bg-white/[0.1] border border-white/10 rounded-lg text-[#EAEAEA] transition-all">Retry</button>
        </div>
      </div>
    )
  }

  const tabs: { key: Tab; label: string }[] = [
    { key: 'posts', label: 'Posts' },
    { key: 'members', label: 'Members' },
    { key: 'about', label: 'About' },
  ]

  return (
    <div className="min-h-screen bg-[#090909] pt-24 pb-16">
      <div className="max-w-4xl mx-auto px-4 sm:px-8">
        <div className="h-48 rounded-2xl bg-white/[0.03] overflow-hidden mb-6">
          {community.cover_image ? (
            <img src={community.cover_image} alt="" className="w-full h-full object-cover" />
          ) : (
            <div className="w-full h-full flex items-center justify-center text-5xl text-white/[0.06]">🏁</div>
          )}
        </div>

        <div className="flex items-start gap-5 mb-8">
          <div className="w-20 h-20 rounded-full bg-white/[0.06] flex items-center justify-center text-2xl shrink-0 overflow-hidden -mt-10 border-4 border-[#090909]">
            {community.avatar ? <img src={community.avatar} alt="" className="w-full h-full object-cover" /> : '👥'}
          </div>
          <div className="flex-1 min-w-0 pt-2">
            <h1 className="text-xl font-semibold text-[#EAEAEA]">{community.name}</h1>
            <p className="text-sm text-[#8F8F8F] mt-1">{community.member_count} members</p>
          </div>
          <button
            onClick={handleJoin}
            className={`px-5 py-2.5 text-xs font-semibold uppercase tracking-wider rounded-xl transition-all ${
              community.is_member
                ? 'bg-white/[0.06] border border-white/10 text-[#8F8F8F]'
                : 'bg-[#EAEAEA] text-[#090909] hover:bg-white'
            }`}
          >
            {community.is_member ? 'Leave' : 'Join'}
          </button>
        </div>

        <div className="flex gap-1 mb-8 p-1 rounded-xl bg-[#111] border border-white/[0.08]">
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

        <motion.div key={activeTab} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.15 }}>
          {activeTab === 'posts' && (
            <div className="space-y-4">
              <form onSubmit={handleCreatePost} className="bg-[#111111] border border-white/[0.08] rounded-2xl p-4">
                <textarea
                  value={newPostContent}
                  onChange={e => setNewPostContent(e.target.value)}
                  placeholder="Write a post..."
                  rows={3}
                  className="w-full bg-transparent text-sm text-[#EAEAEA] placeholder-[#8F8F8F] resize-none focus:outline-none"
                />
                <div className="flex justify-end mt-3">
                  <button
                    type="submit"
                    disabled={!newPostContent.trim() || submittingPost}
                    className="px-4 py-2 text-xs font-semibold uppercase tracking-wider rounded-lg bg-[#EAEAEA] text-[#090909] disabled:opacity-40 transition-all"
                  >
                    {submittingPost ? 'Posting...' : 'Post'}
                  </button>
                </div>
              </form>

              {posts.length === 0 ? (
                <div className="flex flex-col items-center justify-center py-16 text-center">
                  <span className="text-3xl mb-3">📝</span>
                  <p className="text-[#EAEAEA] font-semibold mb-1">No posts yet</p>
                  <p className="text-[#8F8F8F] text-sm">Be the first to share something</p>
                </div>
              ) : (
                posts.map(post => (
                  <div key={post.id} className="bg-[#111111] border border-white/[0.08] rounded-2xl p-5">
                    <div className="flex items-center gap-3 mb-3">
                      <div className="w-9 h-9 rounded-full bg-white/[0.06] flex items-center justify-center text-sm shrink-0">
                        {post.author?.avatar ? <img src={post.author.avatar} alt="" className="w-full h-full rounded-full object-cover" /> : post.author?.name?.charAt(0)?.toUpperCase() || '?'}
                      </div>
                      <div>
                        <p className="text-sm font-medium text-[#EAEAEA]">{post.author?.name || 'Unknown'}</p>
                        <p className="text-xs text-[#8F8F8F]">{new Date(post.created_at).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}</p>
                      </div>
                    </div>
                    <p className="text-sm text-[#EAEAEA] leading-relaxed whitespace-pre-wrap">{post.content}</p>
                    {post.media && post.media.length > 0 && (
                      <div className="mt-3 grid grid-cols-2 gap-2">
                        {post.media.map((url, i) => (
                          <img key={i} src={url} alt="" className="rounded-xl w-full h-40 object-cover" />
                        ))}
                      </div>
                    )}
                    <div className="flex items-center gap-4 mt-4 text-xs text-[#8F8F8F]">
                      <span>❤️ {post.like_count}</span>
                      <span>💬 {post.comment_count}</span>
                    </div>
                  </div>
                ))
              )}
            </div>
          )}

          {activeTab === 'members' && (
            <div className="space-y-3">
              {members.length === 0 ? (
                <div className="flex flex-col items-center justify-center py-16 text-center">
                  <span className="text-3xl mb-3">👥</span>
                  <p className="text-[#EAEAEA] font-semibold mb-1">No members yet</p>
                </div>
              ) : (
                members.map(m => (
                  <div key={m.id} className="bg-[#111111] border border-white/[0.08] rounded-2xl p-4 flex items-center gap-4">
                    <div className="w-10 h-10 rounded-full bg-white/[0.06] flex items-center justify-center text-sm shrink-0">
                      {m.avatar ? <img src={m.avatar} alt="" className="w-full h-full rounded-full object-cover" /> : m.name?.charAt(0)?.toUpperCase() || '?'}
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium text-[#EAEAEA]">{m.name}</p>
                      <p className="text-xs text-[#8F8F8F]">@{m.username}</p>
                    </div>
                    <span className="px-3 py-1 rounded-lg text-[10px] font-semibold uppercase tracking-wider bg-white/[0.04] text-[#8F8F8F] border border-white/[0.08]">
                      {m.role}
                    </span>
                  </div>
                ))
              )}
            </div>
          )}

          {activeTab === 'about' && (
            <div className="bg-[#111111] border border-white/[0.08] rounded-2xl p-6 space-y-6">
              <div>
                <h3 className="text-sm font-semibold text-[#EAEAEA] mb-2">Description</h3>
                <p className="text-sm text-[#8F8F8F] leading-relaxed">{community.description}</p>
              </div>
              {community.rules && community.rules.length > 0 && (
                <div>
                  <h3 className="text-sm font-semibold text-[#EAEAEA] mb-3">Rules</h3>
                  <ul className="space-y-2">
                    {community.rules.map((rule, i) => (
                      <li key={i} className="flex items-start gap-2 text-sm text-[#8F8F8F]">
                        <span className="text-[#EAEAEA] font-medium mt-0.5">{i + 1}.</span>
                        {rule}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              <div>
                <h3 className="text-sm font-semibold text-[#EAEAEA] mb-2">Created</h3>
                <p className="text-sm text-[#8F8F8F]">{new Date(community.created_at).toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' })}</p>
              </div>
            </div>
          )}
        </motion.div>
      </div>
    </div>
  )
}
