'use client'

export default function FanDashboardPage() {
  return (
    <div className="space-y-8 max-w-7xl">
      <h1 className="text-3xl font-black text-white tracking-tight">Fan Dashboard</h1>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: 'Following', value: '42', sub: '8 new this month' },
          { label: 'Saved Vehicles', value: '18', sub: '3 recently viewed' },
          { label: 'Watch Time', value: '247h', sub: '+34h this week' },
          { label: 'Favorite Category', value: 'GT Racing', sub: '75% of watch time' },
        ].map((s) => (
          <div key={s.label} className="glass-card !p-4">
            <div className="text-[10px] uppercase tracking-widest text-white/30">{s.label}</div>
            <div className="text-2xl font-bold text-white mt-1">{s.value}</div>
            <div className="text-[10px] text-white/25 mt-0.5">{s.sub}</div>
          </div>
        ))}
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="glass-card !p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Your AI Feed</h3>
          <div className="space-y-3">
            {[
              { title: 'Maxime R. - Monza Hot Lap', type: 'Video', views: '12K', time: '2 hours ago' },
              { title: 'Sarah K. - Drift Compilation', type: 'Short', views: '45K', time: '5 hours ago' },
              { title: 'Behind the Scenes: Race Day', type: 'Post', likes: 890, time: '1 day ago' },
              { title: 'Live: GT World Challenge', type: 'Live', viewers: '3.4K', time: 'LIVE' },
            ].map((item, i) => (
              <div key={i} className="flex items-center gap-3 p-3 rounded-lg bg-white/[0.03] border border-white/5 hover:bg-white/[0.06] transition-colors cursor-pointer">
                <div className={`w-10 h-10 rounded-lg flex items-center justify-center text-sm shrink-0 ${
                  item.type === 'Live' ? 'bg-red-500/20 text-red-400' : 'bg-white/10 text-white/60'
                }`}>{item.type === 'Live' ? '●' : item.type === 'Short' ? '▤' : item.type === 'Video' ? '▶' : '⊞'}</div>
                <div className="min-w-0 flex-1">
                  <div className="text-sm text-white font-medium">{item.title}</div>
                  <div className="text-xs text-white/30 mt-0.5">{item.views} · {item.time}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
        <div className="glass-card !p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Favorite Categories</h3>
          <div className="space-y-3">
            {[
              { cat: 'GT Racing', pct: 75 },
              { cat: 'Sim Racing', pct: 60 },
              { cat: 'Drift', pct: 45 },
              { cat: 'MotoGP', pct: 30 },
              { cat: 'Engineering', pct: 25 },
            ].map((c) => (
              <div key={c.cat}>
                <div className="flex justify-between text-xs text-white/50 mb-1"><span>{c.cat}</span><span>{c.pct}%</span></div>
                <div className="h-1.5 bg-white/10 rounded"><div className="h-full bg-white rounded" style={{ width: `${c.pct}%` }} /></div>
              </div>
            ))}
          </div>
          <h3 className="text-sm font-semibold text-white mt-6 mb-3">Trending Creators</h3>
          <div className="space-y-2">
            {[
              { name: 'Maxime R.', tag: 'GT Racing', badge: 'Hot' },
              { name: 'Sarah K.', tag: 'Drift', badge: 'Rising' },
              { name: 'Liam N.', tag: 'Sim Racing', badge: 'New' },
            ].map((c) => (
              <div key={c.name} className="flex items-center gap-3 p-2 rounded bg-white/[0.03]">
                <div className="w-8 h-8 rounded-full bg-white/10 flex items-center justify-center text-xs">🏁</div>
                <div className="flex-1">
                  <div className="text-xs font-medium text-white">{c.name}</div>
                  <div className="text-[10px] text-white/30">{c.tag}</div>
                </div>
                <span className="text-[9px] px-2 py-0.5 rounded bg-white/10 text-white/60 uppercase">{c.badge}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
