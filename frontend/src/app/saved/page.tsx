'use client'

import { useState } from 'react'
import Link from 'next/link'

const TABS = ['Posts', 'Videos', 'Shorts', 'Live']

export default function SavedPage() {
  const [tab, setTab] = useState('Posts')

  return (
    <div className="min-h-screen" style={{ backgroundColor: '#090909' }}>
      <div className="max-w-[1200px] mx-auto px-4 sm:px-6 py-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-black tracking-tighter" style={{ color: '#EAEAEA' }}>Saved</h1>
            <p className="text-xs mt-1" style={{ color: '#8F8F8F' }}>Your bookmarked content</p>
          </div>
        </div>

        <div className="flex gap-2 overflow-x-auto pb-4 mb-6" style={{ scrollbarWidth: 'none' }}>
          {TABS.map(t => (
            <button key={t} onClick={() => setTab(t)}
              className="shrink-0 px-4 py-2 rounded-full text-[10px] font-semibold uppercase tracking-wider transition-all"
              style={{
                backgroundColor: tab === t ? '#EAEAEA' : 'rgba(255,255,255,0.04)',
                color: tab === t ? '#090909' : '#8F8F8F',
                border: tab === t ? 'none' : '1px solid rgba(255,255,255,0.08)',
              }}
            >
              {t}
            </button>
          ))}
        </div>

        <div className="flex flex-col items-center justify-center py-24">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1" className="mb-4">
            <path d="M5 5a2 2 0 012-2h10a2 2 0 012 2v16l-7-3.5L5 21V5z" />
          </svg>
          <p className="text-sm" style={{ color: '#8F8F8F' }}>No saved {tab.toLowerCase()} yet</p>
          <p className="text-xs mt-1" style={{ color: 'rgba(255,255,255,0.2)' }}>
            Save content while browsing to find it here
          </p>
          <Link href="/"
            className="mt-4 px-4 py-2 rounded-lg text-xs font-medium transition-all"
            style={{ color: '#EAEAEA', border: '1px solid rgba(255,255,255,0.1)' }}
            onMouseEnter={e => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.06)'}
            onMouseLeave={e => e.currentTarget.style.backgroundColor = 'transparent'}
          >
            Browse Feed
          </Link>
        </div>
      </div>
    </div>
  )
}
