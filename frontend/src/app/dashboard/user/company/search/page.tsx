'use client'

const riders = [
  { name: 'Maxime R.', country: '🇫🇷', category: 'GT Racing', score: 96, followers: '45.2K', status: 'live', engagement: '12.4%', telemetry: 247 },
  { name: 'Sarah K.', country: '🇯🇵', category: 'Drift', score: 91, followers: '28.7K', status: 'online', engagement: '15.8%', telemetry: 189 },
  { name: 'Alex T.', country: '🇬🇧', category: 'Sim Racing', score: 88, followers: '156K', status: 'offline', engagement: '8.2%', telemetry: 412 },
  { name: 'Lucas M.', country: '🇮🇹', category: 'MotoGP', score: 94, followers: '234K', status: 'online', engagement: '10.1%', telemetry: 98 },
  { name: 'Emma W.', country: '🇩🇪', category: 'GT Racing', score: 90, followers: '67.3K', status: 'offline', engagement: '9.7%', telemetry: 156 },
  { name: 'Carlos R.', country: '🇪🇸', category: 'Rally', score: 85, followers: '34.1K', status: 'live', engagement: '14.2%', telemetry: 78 },
]

export default function RiderSearchPage() {
  return (
    <div className="space-y-8 max-w-7xl">
      <h1 className="text-3xl font-black text-white tracking-tight">Rider Search Engine</h1>
      <div className="glass-card !p-6">
        <div className="grid md:grid-cols-4 gap-4 mb-4">
          <input className="input-futuristic" placeholder="Search riders..." />
          <select className="input-futuristic"><option>All Categories</option><option>GT Racing</option><option>Drift</option><option>Sim Racing</option><option>MotoGP</option><option>Rally</option></select>
          <select className="input-futuristic"><option>All Countries</option><option>France</option><option>Japan</option><option>UK</option><option>Italy</option><option>Germany</option></select>
          <select className="input-futuristic"><option>Minimum Score</option><option>90+</option><option>80+</option><option>70+</option></select>
        </div>
        <div className="flex flex-wrap gap-2 mb-4">
          {['Live Now', 'Online', 'Has Telemetry', 'High Engagement', 'Recently Active'].map((f) => (
            <button key={f} className="px-3 py-1 rounded text-[10px] uppercase tracking-wider bg-white/5 text-white/50 hover:bg-white/10 border border-white/10 transition-colors">{f}</button>
          ))}
        </div>
      </div>
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
        {riders.map((r) => (
          <div key={r.name} className="glass-card !p-5 hover:border-white/20 transition-colors group">
            <div className="flex items-start justify-between mb-3">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-white/10 flex items-center justify-center text-sm border border-white/10">{r.country}</div>
                <div>
                  <h3 className="text-sm font-bold text-white">{r.name}</h3>
                  <span className="text-[10px] text-white/30">{r.category}</span>
                </div>
              </div>
              <div className="flex items-center gap-1">
                <span className={`w-2 h-2 rounded-full ${r.status === 'live' ? 'bg-red-500 animate-pulse' : r.status === 'online' ? 'bg-green-400' : 'bg-white/20'}`} />
                <span className="text-[10px] text-white/30">{r.status}</span>
              </div>
            </div>
            <div className="grid grid-cols-3 gap-2 text-center mb-3">
              <div><span className="text-lg font-bold text-white">{r.score}</span><div className="text-[9px] text-white/30">Score</div></div>
              <div><span className="text-lg font-bold text-white">{r.followers}</span><div className="text-[9px] text-white/30">Followers</div></div>
              <div><span className="text-lg font-bold text-white">{r.engagement}</span><div className="text-[9px] text-white/30">Engage</div></div>
            </div>
            <div className="flex gap-2">
              <button className="btn-primary !px-4 !py-1.5 !text-[10px] flex-1">View Profile</button>
              <button className="btn-ghost !px-4 !py-1.5 !text-[10px] flex-1">Contact</button>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
