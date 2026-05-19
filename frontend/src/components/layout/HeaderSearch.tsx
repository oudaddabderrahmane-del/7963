'use client'

import { useState, useRef, useEffect } from 'react'
import { useRouter } from 'next/navigation'

export default function HeaderSearch() {
  const [query, setQuery] = useState('')
  const [focused, setFocused] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)
  const router = useRouter()

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault()
        inputRef.current?.focus()
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (query.trim()) {
      router.push(`/search?q=${encodeURIComponent(query.trim())}`)
      inputRef.current?.blur()
    }
  }

  return (
    <form onSubmit={handleSubmit} className="relative" style={{ width: 420 }}>
      <input
        ref={inputRef}
        type="text"
        value={query}
        onChange={e => setQuery(e.target.value)}
        onFocus={() => setFocused(true)}
        onBlur={() => setTimeout(() => setFocused(false), 200)}
        placeholder="Search riders, vehicles, tracks..."
        className="w-full outline-none text-sm transition-all duration-300"
        style={{
          height: 38,
          paddingLeft: 40,
          paddingRight: 16,
          borderRadius: 9999,
          backgroundColor: focused ? 'rgba(255,255,255,0.08)' : 'rgba(255,255,255,0.04)',
          border: '1px solid rgba(255,255,255,0.08)',
          color: '#EAEAEA',
        }}
      />
      <svg
        className="absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none"
        width="16" height="16" viewBox="0 0 24 24" fill="none"
        stroke="rgba(255,255,255,0.25)" strokeWidth="2"
      >
        <circle cx="11" cy="11" r="8" />
        <line x1="21" y1="21" x2="16.65" y2="16.65" />
      </svg>
      {!focused && !query && (
        <span
          className="absolute right-3 top-1/2 -translate-y-1/2 text-[10px] pointer-events-none"
          style={{ color: 'rgba(255,255,255,0.15)' }}
        >
          ⌘K
        </span>
      )}
    </form>
  )
}
