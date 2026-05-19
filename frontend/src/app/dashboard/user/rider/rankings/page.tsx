'use client'

const categories = [
  { name: 'GT Racing', rank: 12, prev: 14, score: 94, country: '🇲🇦', color: 'text-white' },
  { name: 'Formula Racing', rank: 28, prev: 30, score: 87, country: '🇲🇦', color: 'text-white/70' },
  { name: 'Drift', rank: 8, prev: 9, score: 91, country: '🇲🇦', color: 'text-white' },
  { name: 'Sim Racing', rank: 4, prev: 6, score: 96, country: '🇲🇦', color: 'text-white' },
  { name: 'Endurance', rank: 22, prev: 22, score: 82, country: '🇲🇦', color: 'text-white/50' },
  { name: 'Karting', rank: 15, prev: 18, score: 85, country: '🇲🇦', color: 'text-white/70' },
]

const globalTop = [
  { rank: 1, name: 'Max Verstappen', score: 99, country: '🇳🇱', category: 'Formula Racing' },
  { rank: 2, name: 'Charles Leclerc', score: 98, country: '🇲🇨', category: 'Formula Racing' },
  { rank: 3, name: 'Valentino Rossi', score: 97, country: '🇮🇹', category: 'MotoGP' },
  { rank: 4, name: 'You', score: 96, country: '🇲🇦', category: 'Sim Racing', isUser: true },
  { rank: 5, name: 'Lando Norris', score: 95, country: '🇬🇧', category: 'Formula Racing' },
]

export default function RankingsPage() {
  return (
    <div className="space-y-8 max-w-6xl">
      <h1 className="text-3xl font-black text-white tracking-tight">Rankings</h1>
      <div className="grid grid-cols-2 md:grid-cols-6 gap-4">
        {categories.map((c) => (
          <div key={c.name} className="glass-card !p-4 text-center">
            <div className="text-2xl font-black text-white">#{c.rank}</div>
            <div className="text-[10px] uppercase tracking-wider text-white/30 mt-1">{c.name}</div>
            <div className="flex items-center justify-center gap-1 mt-1">
              <span className={`text-xs ${c.rank < (c.prev || 99) ? 'text-green-400' : c.rank > (c.prev || 0) ? 'text-red-400' : 'text-white/30'}`}>
                {c.prev ? (c.rank < c.prev ? `▲${c.prev - c.rank}` : c.rank > c.prev ? `▼${c.rank - c.prev}` : '–') : '–'}
              </span>
              <span className="text-xs text-white/30">SC {c.score}</span>
            </div>
          </div>
        ))}
      </div>

      <div className="glass-card !p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-semibold text-white">Global Leaderboard</h3>
          <div className="flex gap-2">
            {['Global', 'Local', 'Friends', 'Category'].map((f) => (
              <button key={f} className="px-3 py-1 rounded text-[10px] uppercase tracking-wider bg-white/5 text-white/50 hover:bg-white/10 transition-colors">{f}</button>
            ))}
          </div>
        </div>
        <div className="space-y-1">
          {globalTop.map((r) => (
            <div key={r.rank} className={`flex items-center gap-4 p-3 rounded-lg ${r.isUser ? 'bg-white/10 border border-white/20' : 'bg-white/[0.03] border border-transparent'}`}>
              <span className="text-lg font-black text-white/30 w-6 text-right">#{r.rank}</span>
              <div className="w-8 h-8 rounded-full bg-white/10 flex items-center justify-center text-xs">{r.country}</div>
              <div className="min-w-0 flex-1">
                <div className="text-sm font-medium text-white">{r.name}</div>
                <div className="text-[10px] text-white/30">{r.category}</div>
              </div>
              <div className="text-right">
                <div className="text-sm font-bold text-white">{r.score}</div>
                <div className="text-[10px] text-white/30">Score</div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
