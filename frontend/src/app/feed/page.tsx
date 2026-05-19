'use client'

import { useState, useRef } from 'react'

interface FeedPost {
  id: string
  type: 'post' | 'reel' | 'live'
  author: { name: string; avatar: string; tag: string }
  content: string
  image?: string
  likes: number
  comments: number
  time: string
  category: string
}

const TRENDING: FeedPost[] = [
  { id: '1', type: 'post', author: { name: 'Maverick Racer', avatar: 'MR', tag: 'Pro Rider' }, content: 'New telemetry data from today\'s session at Nürburgring. The AI analysis shows a 2.3s improvement on sector 3.', image: 'https://images.unsplash.com/photo-1583121274602-3e2820c69888?w=600', likes: 2341, comments: 142, time: '12m ago', category: 'Telemetry' },
  { id: '2', type: 'live', author: { name: 'Velocity TV', avatar: 'VT', tag: 'Broadcaster' }, content: 'LIVE: 2025 GT World Challenge - Round 4', image: 'https://images.unsplash.com/photo-1568605117036-5fe5e7bab0b7?w=600', likes: 12800, comments: 892, time: 'LIVE', category: 'Racing' },
  { id: '3', type: 'post', author: { name: 'Aero Dynamics', avatar: 'AD', tag: 'Engineering' }, content: 'Wind tunnel testing for the new hypercar prototype. CFD data available in the Engineering Hub.', image: 'https://images.unsplash.com/photo-1503376780353-7e6692767b70?w=600', likes: 4567, comments: 289, time: '45m ago', category: 'Engineering' },
  { id: '4', type: 'reel', author: { name: 'Drift King', avatar: 'DK', tag: 'Content Creator' }, content: 'Best drift compilation of 2025', image: 'https://images.unsplash.com/photo-1544636331-e26879cd4d9b?w=600', likes: 8921, comments: 567, time: '2h ago', category: 'Drift' },
  { id: '5', type: 'post', author: { name: 'EVolution Racing', avatar: 'ER', tag: 'Team' }, content: 'First podium of the season! Incredible work from the whole team. Full telemetry breakdown coming soon.', image: 'https://images.unsplash.com/photo-1507413245164-6160d8298b31?w=600', likes: 6789, comments: 423, time: '3h ago', category: 'Formula' },
  { id: '6', type: 'live', author: { name: 'MotoGP Official', avatar: 'MG', tag: 'Championship' }, content: 'LIVE: MotoGP Warm-Up Session', image: 'https://images.unsplash.com/photo-1558980664-10be1fad1181?w=600', likes: 15200, comments: 1045, time: 'LIVE', category: 'MotoGP' },
]

const CATEGORIES = ['All', 'Trending', 'Racing', 'MotoGP', 'Drift', 'Engineering', 'Telemetry', 'Sim Racing', 'Cycling']

export default function FeedPage() {
  const [activeCategory, setActiveCategory] = useState('All')
  const [showAI, setShowAI] = useState(true)
  const feedRef = useRef<HTMLDivElement>(null)

  const filtered = activeCategory === 'All' ? TRENDING : TRENDING.filter((p) => p.category === activeCategory)

  return (
    <div className="min-h-screen bg-black pt-20 pb-12">
      <div className="grain-overlay" />
      <div className="page-container relative">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="section-title">
              Feed{' '}
              {showAI && (
                <span className="inline-flex items-center gap-1.5 text-sm font-mono font-normal text-white ml-3">
                  <span className="w-1.5 h-1.5 rounded-full bg-white animate-pulse" />
                  AI Curated
                </span>
              )}
            </h1>
            <p className="section-subtitle">Your personalized motorsport universe</p>
          </div>
          <div className="flex items-center gap-3">
            <button onClick={() => setShowAI(!showAI)}
              className={`px-4 py-2 rounded-lg text-xs font-semibold uppercase tracking-wider transition-all ${
                showAI ? 'bg-white/[0.08] text-white border border-white/20' : 'bg-transparent text-white/25 border border-white/10'
              }`}>AI Feed</button>
            <button className="btn-primary !px-5 !py-2 !text-xs">Create Post</button>
          </div>
        </div>

        <div className="flex gap-3 overflow-x-auto pb-4 mb-6">
          {CATEGORIES.map((cat) => (
            <button key={cat} onClick={() => setActiveCategory(cat)}
              className={`px-5 py-2 rounded-full text-xs font-semibold uppercase tracking-wider whitespace-nowrap transition-all ${
                activeCategory === cat ? 'bg-white text-black' : 'bg-white/5 border border-white/10 text-white/35 hover:text-white/55'
              }`}>{cat}</button>
          ))}
        </div>

        <div ref={feedRef} className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filtered.map((post, i) => (
            <div key={post.id} className="glass-card !p-0 overflow-hidden group" style={{ animationDelay: `${i * 0.1}s` }}>
              {post.image && (
                <div className="relative h-48 overflow-hidden">
                  <img src={post.image} alt="" className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105" />
                  <div className="absolute inset-0 bg-gradient-to-t from-black via-transparent to-transparent" />
                  {post.type === 'live' && <span className="absolute top-3 left-3 live-indicator">Live</span>}
                  {post.type === 'reel' && <span className="absolute top-3 left-3 badge">Reel</span>}
                  <span className="absolute top-3 right-3 badge">{post.category}</span>
                </div>
              )}
              <div className="p-5">
                <div className="flex items-center gap-3 mb-3">
                  <div className="w-10 h-10 rounded-full bg-white/10 flex items-center justify-center text-xs font-bold text-white">
                    {post.author.avatar}
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-semibold text-white truncate">{post.author.name}</p>
                    <p className="text-xs text-white/25">{post.author.tag} · {post.time}</p>
                  </div>
                </div>
                <p className="text-sm text-white/60 leading-relaxed mb-4 line-clamp-2">{post.content}</p>
                <div className="flex items-center gap-4 text-xs text-white/25">
                  <span className="flex items-center gap-1.5">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M20.84 4.61a5.5 5.5 0 00-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 00-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 000-7.78z"/>
                    </svg>
                    {post.likes.toLocaleString()}
                  </span>
                  <span className="flex items-center gap-1.5">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z"/>
                    </svg>
                    {post.comments}
                  </span>
                  <span className="flex items-center gap-1.5 ml-auto">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/>
                      <line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/>
                    </svg>
                    Share
                  </span>
                </div>
              </div>
              <div className="h-0.5 bg-gradient-to-r from-transparent via-white/10 to-transparent" />
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
