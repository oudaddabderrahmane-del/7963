'use client'

import { useState, useEffect, useCallback, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import Link from 'next/link'
import { Search, X, TrendingUp, Clock, ArrowRight, Users, FileVideo, Building2, Briefcase, MapPin } from 'lucide-react'
import apiClient from '@/lib/api/client'

interface SearchResult {
  id: string
  title?: string
  username?: string
  display_name?: string
  description?: string
  content_type?: string
  _index?: string
  _score?: number
  thumbnail?: string
  avatar?: string
  follower_count?: number
  view_count?: number
  duration?: number
  location?: string
  category?: string
}

const TRENDING = ['motorsport', 'hypercar', 'drift', 'track day', 'sim racing', 'supercar', 'MotoGP', 'Formula 1']

export default function SearchPage() {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState<SearchResult[]>([])
  const [suggestions, setSuggestions] = useState<string[]>([])
  const [loading, setLoading] = useState(false)
  const [hasSearched, setHasSearched] = useState(false)
  const [history, setHistory] = useState<string[]>([])
  const inputRef = useRef<HTMLInputElement>(null)
  const debounceRef = useRef<ReturnType<typeof setTimeout>>()

  useEffect(() => {
    inputRef.current?.focus()
    try {
      const saved = JSON.parse(localStorage.getItem('search_history') || '[]')
      setHistory(saved.slice(0, 10))
    } catch {}
  }, [])

  const saveHistory = (q: string) => {
    const updated = [q, ...history.filter(h => h !== q)].slice(0, 10)
    setHistory(updated)
    localStorage.setItem('search_history', JSON.stringify(updated))
  }

  const clearHistory = () => {
    setHistory([])
    localStorage.removeItem('search_history')
  }

  const doSearch = useCallback(async (q: string) => {
    if (!q.trim()) return
    setLoading(true)
    setHasSearched(true)
    saveHistory(q.trim())
    try {
      const res = await apiClient.get('/api/v1/search', { params: { q: q.trim(), page: 1, page_size: 20 } })
      setResults(res.data?.items || [])
    } catch {
      setResults([])
    } finally {
      setLoading(false)
    }
  }, [])

  const handleInput = (value: string) => {
    setQuery(value)
    clearTimeout(debounceRef.current)
    if (value.length >= 2) {
      debounceRef.current = setTimeout(async () => {
        try {
          const res = await apiClient.get('/api/v1/search/autocomplete', { params: { q: value } })
          setSuggestions(res.data?.slice(0, 5).map((s: any) => s.title || s.username || '') || [])
        } catch { setSuggestions([]) }
      }, 200)
    } else {
      setSuggestions([])
    }
  }

  const getIcon = (index?: string) => {
    switch (index) {
      case 'users': return Users
      case 'media': return FileVideo
      case 'companies': return Building2
      case 'jobs': return Briefcase
      case 'tracks': return MapPin
      default: return Search
    }
  }

  const getLink = (item: SearchResult) => {
    switch (item._index) {
      case 'users': return `/profiles/${item.id}`
      case 'media': return `/watch/${item.id}`
      case 'companies': return `/vehicles/companies/${item.id}`
      case 'jobs': return `/jobs/${item.id}`
      case 'tracks': return `/tracks/${item.id}`
      default: return '#'
    }
  }

  return (
    <div className="min-h-screen bg-[#090909] pt-24 pb-16">
      <div className="max-w-3xl mx-auto px-4">
        <div className="relative mb-6">
          <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-[#6F6F6F]" />
          <input
            ref={inputRef}
            value={query}
            onChange={e => handleInput(e.target.value)}
            onKeyDown={e => { if (e.key === 'Enter') doSearch(query) }}
            placeholder="Search riders, cars, tracks, videos..."
            className="w-full pl-12 pr-12 py-3.5 rounded-2xl bg-white/5 border border-white/10 text-[#EAEAEA] text-base placeholder:text-[#6F6F6F] focus:outline-none focus:border-white/20 focus:bg-white/[0.04] transition-all"
          />
          {query && (
            <button onClick={() => { setQuery(''); setSuggestions([]); inputRef.current?.focus() }} className="absolute right-4 top-1/2 -translate-y-1/2 p-1 rounded-lg hover:bg-white/5 transition-colors">
              <X className="w-4 h-4 text-[#6F6F6F]" />
            </button>
          )}
        </div>

        {suggestions.length > 0 && query && !hasSearched && (
          <motion.div initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }} className="mb-6 p-3 rounded-xl bg-white/[0.03] border border-white/[0.06]">
            {suggestions.map((s, i) => (
              <button key={i} onClick={() => { setQuery(s); doSearch(s) }} className="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-[#EAEAEA] hover:bg-white/5 transition-colors text-left">
                <Search className="w-3.5 h-3.5 text-[#6F6F6F]" />
                {s}
              </button>
            ))}
          </motion.div>
        )}

        {!query && !hasSearched && (
          <div className="space-y-8">
            <div>
              <div className="flex items-center gap-2 mb-4">
                <TrendingUp className="w-4 h-4 text-[#8F8F8F]" />
                <h2 className="text-sm font-medium text-[#8F8F8F]">Trending on 7963</h2>
              </div>
              <div className="flex flex-wrap gap-2">
                {TRENDING.map(t => (
                  <button key={t} onClick={() => { setQuery(t); doSearch(t) }} className="px-4 py-2 rounded-full bg-white/5 border border-white/10 text-sm text-[#EAEAEA] hover:bg-white/10 transition-colors">
                    {t}
                  </button>
                ))}
              </div>
            </div>

            {history.length > 0 && (
              <div>
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center gap-2">
                    <Clock className="w-4 h-4 text-[#8F8F8F]" />
                    <h2 className="text-sm font-medium text-[#8F8F8F]">Recent Searches</h2>
                  </div>
                  <button onClick={clearHistory} className="text-xs text-[#6F6F6F] hover:text-[#EAEAEA] transition-colors">Clear</button>
                </div>
                <div className="space-y-1">
                  {history.map((h, i) => (
                    <button key={i} onClick={() => { setQuery(h); doSearch(h) }} className="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-[#EAEAEA] hover:bg-white/5 transition-colors text-left group">
                      <Clock className="w-3.5 h-3.5 text-[#6F6F6F]" />
                      <span className="flex-1">{h}</span>
                      <ArrowRight className="w-3.5 h-3.5 text-[#6F6F6F] opacity-0 group-hover:opacity-100 transition-opacity" />
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {hasSearched && (
          <div>
            {loading ? (
              <div className="space-y-3">
                {Array.from({ length: 5 }).map((_, i) => (
                  <div key={i} className="h-20 rounded-xl bg-white/[0.03] animate-pulse" />
                ))}
              </div>
            ) : results.length === 0 ? (
              <div className="text-center py-16">
                <Search className="w-10 h-10 text-[#6F6F6F] mx-auto mb-3" />
                <p className="text-[#8F8F8F]">No results for &quot;{query}&quot;</p>
                <p className="text-xs text-[#6F6F6F] mt-1">Try different keywords or check spelling</p>
              </div>
            ) : (
              <div className="space-y-2">
                <p className="text-xs text-[#6F6F6F] mb-4">{results.length} result{results.length !== 1 ? 's' : ''} for &quot;{query}&quot;</p>
                {results.map((item, i) => {
                  const Icon = getIcon(item._index)
                  return (
                    <motion.div
                      key={`${item._index}-${item.id}-${i}`}
                      initial={{ opacity: 0, y: 8 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: i * 0.02 }}
                    >
                      <Link href={getLink(item)} className="flex items-center gap-4 p-4 rounded-xl bg-white/[0.03] border border-white/[0.06] hover:bg-white/[0.05] transition-colors group">
                        <div className="w-12 h-12 rounded-xl bg-white/5 flex items-center justify-center flex-shrink-0">
                          {item.thumbnail || item.avatar ? (
                            <img src={item.thumbnail || item.avatar} alt="" className="w-full h-full rounded-xl object-cover" />
                          ) : (
                            <Icon className="w-5 h-5 text-[#6F6F6F]" />
                          )}
                        </div>
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-medium text-[#EAEAEA] truncate group-hover:text-white transition-colors">
                            {item.title || item.display_name || item.username || 'Untitled'}
                          </p>
                          {item.description && <p className="text-xs text-[#8F8F8F] mt-0.5 line-clamp-1">{item.description}</p>}
                          <div className="flex items-center gap-3 text-[11px] text-[#6F6F6F] mt-1">
                            <span className="capitalize">{item._index?.replace('_', ' ') || 'unknown'}</span>
                            {item.follower_count !== undefined && <span>{item.follower_count.toLocaleString()} followers</span>}
                            {item.view_count !== undefined && <span>{item.view_count.toLocaleString()} views</span>}
                            {item.duration && <span>{Math.round(item.duration)}s</span>}
                            {item.location && <span>{item.location}</span>}
                          </div>
                        </div>
                        <ArrowRight className="w-4 h-4 text-[#6F6F6F] opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0" />
                      </Link>
                    </motion.div>
                  )
                })}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
