'use client'

import { useState } from 'react'

const drafts = [
  { title: 'Track day at Nürburgring', status: 'draft', views: 0, date: '2025-06-14' },
  { title: 'New aero kit unboxing', status: 'scheduled', views: 0, date: '2025-06-18' },
  { title: 'Behind the scenes: Race prep', status: 'published', views: 12450, date: '2025-06-10' },
  { title: 'Q&A with fans', status: 'published', views: 8900, date: '2025-06-08' },
]

export default function PostsPage() {
  const [caption, setCaption] = useState('')
  const [media, setMedia] = useState<File | null>(null)

  return (
    <div className="space-y-8 max-w-5xl">
      <h1 className="text-3xl font-black text-white tracking-tight">Posts Manager</h1>
      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Create Post</h3>
        <div className="space-y-4">
          <div className="border-2 border-dashed border-white/10 rounded-xl p-8 text-center hover:border-white/30 transition-colors cursor-pointer">
            <svg className="w-8 h-8 mx-auto mb-2 text-white/30" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"/></svg>
            <p className="text-sm text-white/40">Drop images/videos or click to browse</p>
          </div>
          <textarea value={caption} onChange={(e) => setCaption(e.target.value)} placeholder="Write a caption... AI caption suggestion available"
            className="input-futuristic min-h-[100px] resize-none" />
          <div className="flex items-center gap-3">
            <button className="btn-primary !px-6 !py-2.5 !text-xs">Publish</button>
            <button className="btn-ghost !px-6 !py-2.5 !text-xs">Schedule</button>
            <button className="btn-ghost !px-6 !py-2.5 !text-xs">Generate AI Caption</button>
          </div>
        </div>
      </div>
      <div className="glass-card !p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-semibold text-white">Your Posts</h3>
          <div className="flex gap-2">
            {['All', 'Published', 'Drafts', 'Scheduled'].map((f) => (
              <button key={f} className="px-3 py-1 rounded text-[10px] uppercase tracking-wider bg-white/5 text-white/50 hover:bg-white/10 transition-colors">{f}</button>
            ))}
          </div>
        </div>
        <div className="space-y-2">
          {drafts.map((p) => (
            <div key={p.title} className="flex items-center justify-between p-3 rounded-lg bg-white/[0.03] border border-white/5">
              <div>
                <div className="text-sm text-white font-medium">{p.title}</div>
                <div className="text-[10px] text-white/30 mt-0.5">{p.date} · {p.views.toLocaleString()} views</div>
              </div>
              <span className={`px-2 py-0.5 rounded text-[10px] font-semibold uppercase ${
                p.status === 'published' ? 'bg-white/15 text-white' :
                p.status === 'draft' ? 'bg-white/5 text-white/50' : 'bg-white/10 text-white/70'
              }`}>{p.status}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
