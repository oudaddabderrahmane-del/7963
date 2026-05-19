'use client'

const liveRiders = [
  { name: 'Maxime R.', category: 'GT Racing', stream: 'Practice at Monza', viewers: 3450, telemetry: true, country: '🇫🇷' },
  { name: 'Carlos R.', category: 'Rally', stream: 'Mountain Run Session', viewers: 2100, telemetry: true, country: '🇪🇸' },
]

const pastStreams = [
  { name: 'Sarah K.', category: 'Drift', stream: 'Drift Championship Final', views: '45K', date: '2 days ago' },
  { name: 'Alex T.', category: 'Sim Racing', stream: '24H Le Mans Virtual', views: '128K', date: '1 week ago' },
]

export default function LiveWatchPage() {
  return (
    <div className="space-y-8 max-w-6xl">
      <h1 className="text-3xl font-black text-white tracking-tight">Live Watch Center</h1>
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="glass-card !p-0 !rounded-xl overflow-hidden">
          <div className="aspect-video bg-white/[0.03] flex items-center justify-center border-b border-white/10">
            <div className="text-center">
              <div className="w-16 h-16 mx-auto mb-3 rounded-full bg-red-500/20 flex items-center justify-center">
                <span className="w-4 h-4 rounded-full bg-red-500 animate-pulse" />
              </div>
              <p className="text-sm text-white/40">Live Stream Preview</p>
              <p className="text-xs text-white/20 mt-1">Click to watch with telemetry overlay</p>
            </div>
          </div>
          <div className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-sm font-bold text-white">Practice at Monza</h3>
                <div className="flex items-center gap-2 text-xs text-white/40 mt-1">
                  <span className="w-2 h-2 rounded-full bg-red-500 animate-pulse" /> LIVE
                  <span>Maxime R.</span>
                  <span>GT Racing</span>
                </div>
              </div>
              <span className="text-xs text-white/30">👁 3,450 watching</span>
            </div>
          </div>
        </div>
        <div className="space-y-4">
          <h3 className="text-sm font-semibold text-white">Live Telemetry</h3>
          <div className="glass-card !p-4">
            <div className="space-y-3">
              <div><div className="flex justify-between text-xs text-white/50 mb-1"><span>Current Lap</span><span>1:42.3</span></div><div className="h-1.5 bg-white/10 rounded"><div className="h-full w-[65%] bg-white rounded" /></div></div>
              <div><div className="flex justify-between text-xs text-white/50 mb-1"><span>Speed</span><span>287 km/h</span></div><div className="h-1.5 bg-white/10 rounded"><div className="h-full w-[82%] bg-white rounded" /></div></div>
              <div><div className="flex justify-between text-xs text-white/50 mb-1"><span>Braking</span><span>7.2 G</span></div><div className="h-1.5 bg-white/10 rounded"><div className="h-full w-[78%] bg-white rounded" /></div></div>
              <div><div className="flex justify-between text-xs text-white/50 mb-1"><span>Reaction Score</span><span>94%</span></div><div className="h-1.5 bg-white/10 rounded"><div className="h-full w-[94%] bg-white rounded" /></div></div>
            </div>
          </div>
          <div className="glass-card !p-4">
            <h3 className="text-xs font-semibold text-white mb-2">Audience Reaction</h3>
            <div className="flex items-center gap-4 text-xs text-white/30">
              <span>❤ 234</span>
              <span>💬 89</span>
              <span>📊 92% positive</span>
            </div>
          </div>
        </div>
      </div>
      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Past Streams</h3>
        <div className="space-y-2">
          {pastStreams.map((s) => (
            <div key={s.stream} className="flex items-center justify-between p-3 rounded bg-white/[0.03] border border-white/5">
              <div>
                <div className="text-sm text-white font-medium">{s.stream}</div>
                <div className="text-xs text-white/30 mt-1">{s.name} · {s.category}</div>
              </div>
              <div className="text-right">
                <div className="text-xs text-white/50">{s.views} views</div>
                <div className="text-[10px] text-white/20">{s.date}</div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
