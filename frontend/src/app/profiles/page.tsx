'use client'

import { useState } from 'react'

interface RiderProfile {
  id: string
  name: string
  tag: string
  avatar: string
  banner: string
  sport: string
  team: string
  country: string
  followers: number
  ranking: number
  wins: number
  poles: number
  podiums: number
  status: 'online' | 'offline' | 'racing'
  specialties: string[]
}

const RIDERS: RiderProfile[] = [
  { id: '1', name: 'Marco Rossi', tag: 'The Italian Stallion', avatar: 'MR', banner: '', sport: 'Formula Racing', team: 'Scuderia 7963', country: 'Italy', followers: 124000, ranking: 1, wins: 12, poles: 8, podiums: 16, status: 'racing', specialties: ['Formula 1', 'GT3', 'Sim Racing'] },
  { id: '2', name: 'Akira Tanaka', tag: 'Drift Master', avatar: 'AT', banner: '', sport: 'Drift', team: 'Team D-MAX', country: 'Japan', followers: 89000, ranking: 2, wins: 8, poles: 5, podiums: 11, status: 'online', specialties: ['Drift', 'Time Attack', 'Touge'] },
  { id: '3', name: 'Elena Hartmann', tag: 'Precision Engineer', avatar: 'EH', banner: '', sport: 'GT Racing', team: 'Porsche Motorsport', country: 'Germany', followers: 67000, ranking: 3, wins: 6, poles: 7, podiums: 9, status: 'racing', specialties: ['GT3', 'Endurance', 'Data Analysis'] },
  { id: '4', name: 'James Okafor', tag: 'The Lion', avatar: 'JO', banner: '', sport: 'Rally', team: 'Toyota Gazoo', country: 'Kenya', followers: 78000, ranking: 4, wins: 5, poles: 3, podiums: 8, status: 'offline', specialties: ['Rally', 'Off-Road', 'Safari'] },
  { id: '5', name: 'Sofia Chen', tag: 'Aero Queen', avatar: 'SC', banner: '', sport: 'MotoGP', team: 'Ducati Lenovo', country: 'China', followers: 145000, ranking: 5, wins: 10, poles: 9, podiums: 14, status: 'racing', specialties: ['MotoGP', 'Supersport', 'Engineering'] },
  { id: '6', name: 'Lars Johansson', tag: 'Iceman', avatar: 'LJ', banner: '', sport: 'Rally', team: 'Hyundai Motorsport', country: 'Sweden', followers: 56000, ranking: 6, wins: 4, poles: 2, podiums: 7, status: 'online', specialties: ['Rally', 'Ice Racing', 'Hill Climb'] },
]

const SPORTS = ['All', 'Formula Racing', 'GT Racing', 'Drift', 'Rally', 'MotoGP', 'Sim Racing']

export default function ProfilesPage() {
  const [sport, setSport] = useState('All')
  const [search, setSearch] = useState('')

  const filtered = RIDERS.filter((r) => {
    if (sport !== 'All' && r.sport !== sport) return false
    if (search && !r.name.toLowerCase().includes(search.toLowerCase())) return false
    return true
  })

  return (
    <div className="min-h-screen bg-black pt-20 pb-12">
      <div className="fixed inset-0 bg-gradient-radial from-transparent via-black/80 to-black pointer-events-none" />

      <div className="page-container relative">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="section-title text-white">Rider Profiles</h1>
            <p className="section-subtitle">Discover athletes, analyse performance, follow your favourites</p>
          </div>
          <div className="flex items-center gap-3">
            <button className="btn-ghost !px-4 !py-2 !text-xs">Leaderboard</button>
            <button className="btn-primary !px-4 !py-2 !text-xs">My Profile</button>
          </div>
        </div>

        <div className="flex flex-wrap gap-3 mb-6">
          <div className="relative flex-1 min-w-[200px] max-w-xs">
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="input-futuristic !pl-10"
              placeholder="Search riders..."
            />
            <svg className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/>
            </svg>
          </div>
          {SPORTS.map((s) => (
            <button key={s} onClick={() => setSport(s)}
              className={`px-4 py-2 rounded-full text-xs font-semibold uppercase tracking-wider transition-all ${
                sport === s ? 'bg-white/10 border border-white/20 text-white'
                : 'bg-white/5 border border-white/10 text-white/40 hover:text-white/60'
              }`}>{s}</button>
          ))}
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filtered.map((rider, i) => (
            <div key={rider.id} className="glass-card !p-0 overflow-hidden group animate-fade-in"
              style={{ animationDelay: `${i * 0.08}s` }}>
              <div className="h-24 bg-white/5 relative overflow-hidden">
                <div className="absolute -top-6 -right-6 w-20 h-20 border border-white/[0.06] rounded-full" />
                <div className="absolute -bottom-6 -left-6 w-20 h-20 border border-white/[0.06] rounded-full" />
                <div className={`absolute top-3 right-3 w-2.5 h-2.5 rounded-full ${
                  rider.status === 'racing' ? 'bg-white shadow-[0_0_8px_rgba(255,255,255,0.5)] animate-pulse' :
                  rider.status === 'online' ? 'bg-white/60 shadow-[0_0_8px_rgba(255,255,255,0.3)]' :
                  'bg-white/20'
                }`} />
              </div>
              <div className="px-5 pb-5">
                <div className="flex items-end gap-4 -mt-8 mb-4">
                  <div className="w-16 h-16 rounded-full bg-white flex items-center justify-center text-lg font-bold text-black shadow-lg shrink-0">
                    {rider.avatar}
                  </div>
                  <div className="mt-8">
                    <h3 className="text-lg font-bold text-white">{rider.name}</h3>
                    <p className="text-xs text-white/40">{rider.tag}</p>
                  </div>
                  <div className="ml-auto mt-8">
                    <span className="text-sm font-mono font-bold text-white">#{rider.ranking}</span>
                  </div>
                </div>

                <div className="flex flex-wrap gap-2 mb-4">
                  <span className="badge text-[10px]">{rider.sport}</span>
                  <span className="bg-white/5 text-white/30 px-2 py-1 rounded text-[10px]">{rider.team}</span>
                  <span className="bg-white/5 text-white/30 px-2 py-1 rounded text-[10px]">{rider.country}</span>
                </div>

                <div className="grid grid-cols-3 gap-3 mb-4">
                  {[
                    { label: 'Wins', value: rider.wins },
                    { label: 'Poles', value: rider.poles },
                    { label: 'Podiums', value: rider.podiums },
                  ].map((s) => (
                    <div key={s.label} className="text-center">
                      <p className="text-xl font-bold font-mono text-white">{s.value}</p>
                      <p className="text-[10px] text-white/30 uppercase tracking-wider">{s.label}</p>
                    </div>
                  ))}
                </div>

                <div className="flex flex-wrap gap-1.5 mb-4">
                  {rider.specialties.map((sp) => (
                    <span key={sp} className="text-[10px] text-white/30 bg-white/5 px-2 py-0.5 rounded">{sp}</span>
                  ))}
                </div>

                <div className="flex items-center justify-between">
                  <span className="text-xs text-white/30">{rider.followers.toLocaleString()} followers</span>
                  <button className="btn-ghost !px-4 !py-1.5 !text-[10px]">View Profile</button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
