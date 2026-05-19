'use client'

import { useState } from 'react'

interface LeaderboardEntry {
  rank: number
  name: string
  avatar: string
  sport: string
  team: string
  score: number
  wins: number
  podiums: number
  trend: 'up' | 'down' | 'stable'
  change: number
}

const LEADERBOARD: LeaderboardEntry[] = [
  { rank: 1, name: 'Marco Rossi', avatar: 'MR', sport: 'Formula Racing', team: 'Scuderia 7963', score: 9847, wins: 12, podiums: 16, trend: 'up', change: 2 },
  { rank: 2, name: 'Sofia Chen', avatar: 'SC', sport: 'MotoGP', team: 'Ducati Lenovo', score: 9721, wins: 10, podiums: 14, trend: 'up', change: 1 },
  { rank: 3, name: 'Akira Tanaka', avatar: 'AT', sport: 'Drift', team: 'Team D-MAX', score: 9589, wins: 8, podiums: 11, trend: 'stable', change: 0 },
  { rank: 4, name: 'Elena Hartmann', avatar: 'EH', sport: 'GT Racing', team: 'Porsche Motorsport', score: 9345, wins: 6, podiums: 9, trend: 'up', change: 3 },
  { rank: 5, name: 'James Okafor', avatar: 'JO', sport: 'Rally', team: 'Toyota Gazoo', score: 9123, wins: 5, podiums: 8, trend: 'down', change: -1 },
  { rank: 6, name: 'Lars Johansson', avatar: 'LJ', sport: 'Rally', team: 'Hyundai Motorsport', score: 8876, wins: 4, podiums: 7, trend: 'stable', change: 0 },
  { rank: 7, name: 'Yuki Tanaka', avatar: 'YT', sport: 'Drift', team: 'Toyota GR', score: 8654, wins: 3, podiums: 6, trend: 'up', change: 4 },
  { rank: 8, name: 'Max Weber', avatar: 'MW', sport: 'Formula Racing', team: 'Red Bull Racing', score: 8432, wins: 4, podiums: 5, trend: 'down', change: -2 },
  { rank: 9, name: 'Carlos Silva', avatar: 'CS', sport: 'GT Racing', team: 'Ferrari GT', score: 8211, wins: 2, podiums: 4, trend: 'up', change: 1 },
  { rank: 10, name: 'Anna Kowalski', avatar: 'AK', sport: 'MotoGP', team: 'Yamaha Factory', score: 7989, wins: 1, podiums: 3, trend: 'stable', change: 0 },
]

const SPORTS = ['All', 'Formula Racing', 'GT Racing', 'Drift', 'Rally', 'MotoGP']

export default function LeaderboardPage() {
  const [sport, setSport] = useState('All')
  const [timeframe, setTimeframe] = useState<'season' | 'month' | 'week'>('season')

  const filtered = sport === 'All' ? LEADERBOARD : LEADERBOARD.filter((r) => r.sport === sport)

  return (
    <div className="min-h-screen bg-black pt-20 pb-12">

      <div className="page-container relative">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="section-title text-white">Leaderboard</h1>
            <p className="section-subtitle">Top performers across all motorsport disciplines</p>
          </div>
          <div className="flex items-center gap-2 bg-white/[0.03] rounded-lg p-1">
            {(['season', 'month', 'week'] as const).map((t) => (
              <button key={t} onClick={() => setTimeframe(t)}
                className={`px-4 py-2 rounded-md text-xs font-semibold uppercase tracking-wider transition-all ${
                  timeframe === t ? 'bg-white/10 text-white' : 'text-white/30 hover:text-white/50'
                }`}>{t}</button>
            ))}
          </div>
        </div>

        <div className="flex gap-3 mb-6">
          {SPORTS.map((s) => (
            <button key={s} onClick={() => setSport(s)}
              className={`px-4 py-2 rounded-full text-xs font-semibold uppercase tracking-wider transition-all ${
                sport === s ? 'bg-white/10 border border-white/20 text-white'
                : 'bg-white/5 border border-white/10 text-white/40 hover:text-white/60'
              }`}>{s}</button>
          ))}
        </div>

        <div className="glass-card !p-0 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-white/[0.06]">
                  <th className="text-left py-4 px-6 text-[10px] text-white/30 uppercase tracking-wider font-semibold">Rank</th>
                  <th className="text-left py-4 px-6 text-[10px] text-white/30 uppercase tracking-wider font-semibold">Rider</th>
                  <th className="text-left py-4 px-6 text-[10px] text-white/30 uppercase tracking-wider font-semibold hidden md:table-cell">Sport</th>
                  <th className="text-left py-4 px-6 text-[10px] text-white/30 uppercase tracking-wider font-semibold hidden lg:table-cell">Team</th>
                  <th className="text-center py-4 px-6 text-[10px] text-white/30 uppercase tracking-wider font-semibold">Wins</th>
                  <th className="text-center py-4 px-6 text-[10px] text-white/30 uppercase tracking-wider font-semibold hidden sm:table-cell">Podiums</th>
                  <th className="text-right py-4 px-6 text-[10px] text-white/30 uppercase tracking-wider font-semibold">Score</th>
                  <th className="text-center py-4 px-6 text-[10px] text-white/30 uppercase tracking-wider font-semibold">Trend</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((rider) => (
                  <tr key={rider.rank} className="border-b border-[rgba(255,255,255,0.03)] hover:bg-white/[0.02] transition-colors">
                    <td className="py-4 px-6">
                      <span className={`text-lg font-bold font-mono ${
                        rider.rank <= 3
                          ? rider.rank === 1 ? 'text-white' : rider.rank === 2 ? 'text-white' : 'text-white'
                          : 'text-white/40'
                      }`}>#{rider.rank}</span>
                    </td>
                    <td className="py-4 px-6">
                      <div className="flex items-center gap-3">
                        <div className={`w-10 h-10 rounded-full flex items-center justify-center text-xs font-bold ${
                          rider.rank === 1 ? 'bg-white' :
                          rider.rank <= 3 ? 'bg-white/50' :
                          'bg-white/10'
                        } text-white`}>{rider.avatar}</div>
                        <div>
                          <p className="font-semibold text-white">{rider.name}</p>
                          <p className="text-xs text-white/40">{rider.team}</p>
                        </div>
                      </div>
                    </td>
                    <td className="py-4 px-6 text-white/60 hidden md:table-cell">
                      <span className="badge text-[10px]">{rider.sport}</span>
                    </td>
                    <td className="py-4 px-6 text-white/40 text-sm hidden lg:table-cell">{rider.team}</td>
                    <td className="py-4 px-6 text-center">
                      <span className="text-white font-mono font-semibold">{rider.wins}</span>
                    </td>
                    <td className="py-4 px-6 text-center text-white/60 font-mono hidden sm:table-cell">{rider.podiums}</td>
                    <td className="py-4 px-6 text-right">
                      <span className="text-white font-mono font-bold">{rider.score.toLocaleString()}</span>
                    </td>
                    <td className="py-4 px-6 text-center">
                      <span className={`inline-flex items-center gap-1 text-xs font-semibold ${
                        rider.trend === 'up' ? 'text-white/60' :
                        rider.trend === 'down' ? 'text-white' : 'text-white/40'
                      }`}>
                        {rider.trend === 'up' && <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="18 15 12 9 6 15"/></svg>}
                        {rider.trend === 'down' && <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="6 9 12 15 18 9"/></svg>}
                        {rider.trend === 'stable' && <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="5" y1="12" x2="19" y2="12"/></svg>}
                        {rider.change > 0 ? `+${rider.change}` : rider.change}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  )
}
