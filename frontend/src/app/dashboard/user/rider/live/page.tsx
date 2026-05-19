'use client'

const pastStreams = [
  { title: 'Spa Francorchamps Practice Session', viewers: 12450, duration: '2h 14m', date: '3 days ago', peak: '3.2K' },
  { title: 'Garage Tour & Setup Talk', viewers: 8700, duration: '1h 05m', date: '1 week ago', peak: '1.8K' },
  { title: 'Sim Racing: 24h of Le Mans', viewers: 34200, duration: '8h 22m', date: '2 weeks ago', peak: '5.7K' },
]

export default function LivePage() {
  return (
    <div className="space-y-8 max-w-5xl">
      <h1 className="text-3xl font-black text-white tracking-tight">Live Studio</h1>
      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Go Live</h3>
        <div className="grid md:grid-cols-2 gap-6">
          <div className="space-y-4">
            <input className="input-futuristic" placeholder="Stream title" />
            <textarea className="input-futuristic min-h-[100px] resize-none" placeholder="Stream description" />
            <div className="flex flex-wrap gap-3">
              <label className="flex items-center gap-2 text-xs text-white/50"><input type="checkbox" className="rounded border-white/20" /> Enable telemetry overlay</label>
              <label className="flex items-center gap-2 text-xs text-white/50"><input type="checkbox" className="rounded border-white/20" /> Auto-record stream</label>
              <label className="flex items-center gap-2 text-xs text-white/50"><input type="checkbox" className="rounded border-white/20" /> Chat moderation AI</label>
            </div>
            <button className="btn-primary !px-8 !py-3 !text-sm flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-red-500 animate-pulse" /> Go Live
            </button>
          </div>
          <div className="bg-white/[0.03] rounded-xl p-6 border border-white/10 flex flex-col items-center justify-center text-center">
            <svg className="w-16 h-16 text-white/20 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z"/></svg>
            <p className="text-sm text-white/40">Preview will appear here</p>
            <p className="text-xs text-white/20 mt-2">Start your stream to see live preview</p>
          </div>
        </div>
      </div>
      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Past Streams</h3>
        <div className="space-y-2">
          {pastStreams.map((s) => (
            <div key={s.title} className="flex items-center justify-between p-3 rounded-lg bg-white/[0.03] border border-white/5">
              <div>
                <div className="text-sm text-white font-medium">{s.title}</div>
                <div className="flex items-center gap-3 text-[10px] text-white/30 mt-1">
                  <span>👁 {s.viewers.toLocaleString()} views</span>
                  <span>⚡ {s.peak} peak</span>
                  <span>⏱ {s.duration}</span>
                </div>
              </div>
              <span className="text-[10px] text-white/30">{s.date}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
