'use client'

import { useState } from 'react'

const shorts = [
  { title: 'Pit stop in 15 seconds', views: '45K', likes: 3200, date: '2 days ago' },
  { title: 'Acceleration test: 0-300 km/h', views: '128K', likes: 8900, date: '1 week ago' },
  { title: 'Drift practice session', views: '67K', likes: 5400, date: '2 weeks ago' },
]

export default function ShortsPage() {
  const [file, setFile] = useState<File | null>(null)
  return (
    <div className="space-y-8 max-w-5xl">
      <h1 className="text-3xl font-black text-white tracking-tight">Shorts Studio</h1>
      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Upload Short</h3>
        <div className="border-2 border-dashed border-white/10 rounded-xl p-12 text-center hover:border-white/30 transition-colors cursor-pointer">
          <svg className="w-10 h-10 mx-auto mb-3 text-white/30" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z"/></svg>
          <p className="text-sm text-white/40">Upload a vertical video (9:16, max 60s)</p>
          <p className="text-xs text-white/20 mt-1">MP4, MOV · Up to 500MB</p>
        </div>
        <div className="mt-4 space-y-3">
          <input className="input-futuristic" placeholder="Short title" />
          <textarea className="input-futuristic min-h-[80px] resize-none" placeholder="Description, hashtags..." />
          <div className="flex items-center gap-3">
            <button className="btn-primary !px-6 !py-2.5 !text-xs">Upload</button>
            <button className="btn-ghost !px-6 !py-2.5 !text-xs">Schedule</button>
          </div>
        </div>
      </div>
      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Your Shorts</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {shorts.map((s) => (
            <div key={s.title} className="aspect-[9/16] bg-white/[0.03] rounded-xl border border-white/10 p-3 flex flex-col justify-end hover:border-white/20 transition-colors cursor-pointer">
              <div className="text-xs font-medium text-white">{s.title}</div>
              <div className="flex items-center justify-between mt-1 text-[10px] text-white/30">
                <span>{s.views} views</span>
                <span>❤ {s.likes}</span>
              </div>
              <div className="text-[10px] text-white/20 mt-0.5">{s.date}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
