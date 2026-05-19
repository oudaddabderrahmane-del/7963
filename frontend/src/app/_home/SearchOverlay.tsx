'use client'

import { useState, useRef, useEffect } from 'react'
import Link from 'next/link'
import { motion, AnimatePresence } from 'framer-motion'
import { globalSearch } from '@/lib/api/social'
import { autocomplete } from '@/lib/api/ai'

export default function SearchOverlay({ open, onClose }: {
  open: boolean
  onClose: () => void
}) {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState<any>(null)
  const [loading, setLoading] = useState(false)
  const [suggestions, setSuggestions] = useState<string[]>([])
  const inputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    if (open) { setQuery(''); setResults(null); setSuggestions([]); setTimeout(() => inputRef.current?.focus(), 100) }
  }, [open])

  useEffect(() => {
    if (!query.trim()) { setSuggestions([]); setResults(null); return }
    const timer = setTimeout(async () => {
      setLoading(true)
      try {
        const [sug, res] = await Promise.all([
          autocomplete(query).catch(() => []),
          globalSearch(query).catch(() => ({ riders: [], companies: [], content: [], events: [] })),
        ])
        setSuggestions(sug.slice(0, 5))
        setResults(res)
      } catch { /* noop */ }
      finally { setLoading(false) }
    }, 300)
    return () => clearTimeout(timer)
  }, [query])

  const count = results
    ? results.riders.length + results.companies.length + results.content.length + results.events.length
    : 0

  return (
    <AnimatePresence>
      {open && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 z-[60] flex items-start justify-center pt-20 sm:pt-32"
          style={{ backgroundColor: 'rgba(0,0,0,0.85)', backdropFilter: 'blur(8px)' }}
          onClick={onClose}
        >
          <motion.div
            initial={{ opacity: 0, y: -20, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -20, scale: 0.95 }}
            transition={{ duration: 0.2 }}
            className="w-full max-w-xl mx-4 overflow-hidden rounded-2xl"
            style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
            onClick={e => e.stopPropagation()}
          >
            <div className="flex items-center gap-3 p-4" style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="2">
                <circle cx="11" cy="11" r="8" /><line x1="21" y1="21" x2="16.65" y2="16.65" />
              </svg>
              <input
                ref={inputRef}
                type="text"
                value={query}
                onChange={e => setQuery(e.target.value)}
                placeholder="Search riders, companies, tracks, vehicles..."
                className="flex-1 bg-transparent text-sm outline-none"
                style={{ color: '#EAEAEA' }}
              />
              <button onClick={onClose} className="text-[10px]" style={{ color: '#8F8F8F' }}>ESC</button>
            </div>

            {loading && (
              <div className="p-6 text-center">
                <div className="w-5 h-5 rounded-full animate-spin mx-auto"
                  style={{ border: '1px solid rgba(255,255,255,0.1)', borderTopColor: '#8F8F8F' }} />
              </div>
            )}

            {suggestions.length > 0 && !results && (
              <div className="p-3 space-y-1">
                {suggestions.map(s => (
                  <button key={s} onClick={() => setQuery(s)}
                    className="w-full text-left px-3 py-2 rounded-lg text-xs transition-all"
                    style={{ color: '#8F8F8F' }}
                    onMouseEnter={e => { e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.04)'; e.currentTarget.style.color = '#EAEAEA' }}
                    onMouseLeave={e => { e.currentTarget.style.backgroundColor = 'transparent'; e.currentTarget.style.color = '#8F8F8F' }}
                  >
                    {s}
                  </button>
                ))}
              </div>
            )}

            {results && count === 0 && query && (
              <div className="p-6 text-center text-xs" style={{ color: 'rgba(255,255,255,0.2)' }}>
                No results for &ldquo;{query}&rdquo;
              </div>
            )}

            {results && count > 0 && (
              <div className="p-3 space-y-3 max-h-80 overflow-y-auto">
                {results.riders?.length > 0 && (
                  <div>
                    <p className="text-[9px] uppercase tracking-wider px-3 mb-1" style={{ color: 'rgba(255,255,255,0.2)' }}>
                      Riders ({results.riders.length})
                    </p>
                    {results.riders.slice(0, 3).map((r: any) => (
                      <Link key={r.id} href={`/profiles/${r.id}`}
                        className="flex items-center gap-3 px-3 py-2 rounded-lg transition-all"
                        onMouseEnter={e => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.04)'}
                        onMouseLeave={e => e.currentTarget.style.backgroundColor = 'transparent'}
                      >
                        <div className="w-8 h-8 rounded-full flex items-center justify-center text-[10px] font-bold"
                          style={{ backgroundColor: 'rgba(255,255,255,0.04)', color: '#8F8F8F' }}
                        >
                          {r.name?.charAt(0) || 'R'}
                        </div>
                        <p className="text-xs truncate" style={{ color: '#EAEAEA' }}>{r.name || r.username}</p>
                      </Link>
                    ))}
                  </div>
                )}
                {results.companies?.length > 0 && (
                  <div>
                    <p className="text-[9px] uppercase tracking-wider px-3 mb-1" style={{ color: 'rgba(255,255,255,0.2)' }}>
                      Companies ({results.companies.length})
                    </p>
                    {results.companies.slice(0, 3).map((c: any) => (
                      <Link key={c.id} href={`/companies/${c.id}`}
                        className="flex items-center gap-3 px-3 py-2 rounded-lg transition-all"
                        onMouseEnter={e => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.04)'}
                        onMouseLeave={e => e.currentTarget.style.backgroundColor = 'transparent'}
                      >
                        <div className="w-8 h-8 rounded-lg flex items-center justify-center text-[10px] font-bold"
                          style={{ backgroundColor: 'rgba(255,255,255,0.04)', color: '#8F8F8F' }}
                        >
                          {c.name?.charAt(0) || 'C'}
                        </div>
                        <p className="text-xs truncate" style={{ color: '#EAEAEA' }}>{c.name}</p>
                      </Link>
                    ))}
                  </div>
                )}
                {results.content?.length > 0 && (
                  <div>
                    <p className="text-[9px] uppercase tracking-wider px-3 mb-1" style={{ color: 'rgba(255,255,255,0.2)' }}>
                      Content ({results.content.length})
                    </p>
                    <div className="grid grid-cols-3 gap-2 px-3">
                      {results.content.slice(0, 6).map((c: any) => (
                        <Link key={c.id} href={c.url || '/feed'}
                          className="aspect-video rounded-lg flex items-center justify-center text-[8px] transition-all"
                          style={{ backgroundColor: 'rgba(255,255,255,0.04)', color: '#8F8F8F' }}
                          onMouseEnter={e => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.06)'}
                          onMouseLeave={e => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.04)'}
                        >
                          {c.title?.slice(0, 20) || 'Content'}
                        </Link>
                      ))}
                    </div>
                  </div>
                )}
                {results.events?.length > 0 && (
                  <div>
                    <p className="text-[9px] uppercase tracking-wider px-3 mb-1" style={{ color: 'rgba(255,255,255,0.2)' }}>
                      Events ({results.events.length})
                    </p>
                    {results.events.slice(0, 3).map((e: any) => (
                      <Link key={e.id} href="/motorsport"
                        className="flex items-center gap-3 px-3 py-2 rounded-lg transition-all"
                        onMouseEnter={e => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.04)'}
                        onMouseLeave={e => e.currentTarget.style.backgroundColor = 'transparent'}
                      >
                        <p className="text-xs truncate" style={{ color: '#EAEAEA' }}>{e.title}</p>
                        <span className="text-[8px]" style={{ color: 'rgba(255,255,255,0.2)' }}>{e.type || e.category}</span>
                      </Link>
                    ))}
                  </div>
                )}
              </div>
            )}

            {!query && !loading && (
              <div className="p-6 text-center text-[10px]" style={{ color: 'rgba(255,255,255,0.12)' }}>
                Search across riders, companies, content, and events
              </div>
            )}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
