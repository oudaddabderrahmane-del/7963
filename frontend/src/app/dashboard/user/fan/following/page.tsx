'use client'

const creators = [
  { name: 'Maxime R.', category: 'GT Racing', followers: '45.2K', status: 'live', country: '🇫🇷' },
  { name: 'Sarah K.', category: 'Drift', followers: '28.7K', status: 'online', country: '🇯🇵' },
  { name: 'Alex T.', category: 'Sim Racing', followers: '156K', status: 'offline', country: '🇬🇧' },
]

export default function FollowingPage() {
  return (
    <div className="space-y-8 max-w-5xl">
      <h1 className="text-3xl font-black text-white tracking-tight">Following</h1>
      <div className="space-y-2">
        {creators.map((c) => (
          <div key={c.name} className="glass-card !p-4 flex items-center gap-4">
            <div className="w-12 h-12 rounded-full bg-white/10 flex items-center justify-center text-lg border border-white/10">{c.country}</div>
            <div className="min-w-0 flex-1">
              <div className="flex items-center gap-2">
                <span className="text-sm font-bold text-white">{c.name}</span>
                <span className={`w-2 h-2 rounded-full ${c.status === 'live' ? 'bg-red-500 animate-pulse' : c.status === 'online' ? 'bg-green-400' : 'bg-white/20'}`} />
                <span className="text-[10px] text-white/30">{c.status}</span>
              </div>
              <div className="text-xs text-white/40 mt-0.5">{c.category} · {c.followers} followers</div>
            </div>
            <button className="btn-primary !px-4 !py-1.5 !text-[10px]">View Profile</button>
          </div>
        ))}
      </div>
    </div>
  )
}
