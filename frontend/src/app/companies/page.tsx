'use client'

import { useState } from 'react'

interface SponsorDeal {
  id: string
  rider: string
  avatar: string
  sport: string
  value: string
  status: 'active' | 'pending' | 'negotiating'
  duration: string
}

const DEALS: SponsorDeal[] = [
  { id: '1', rider: 'Marco Rossi', avatar: 'MR', sport: 'Formula Racing', value: '$250K', status: 'active', duration: '12 months' },
  { id: '2', rider: 'Sofia Chen', avatar: 'SC', sport: 'MotoGP', value: '$180K', status: 'active', duration: '24 months' },
  { id: '3', rider: 'Akira Tanaka', avatar: 'AT', sport: 'Drift', value: '$95K', status: 'negotiating', duration: '6 months' },
  { id: '4', rider: 'Elena Hartmann', avatar: 'EH', sport: 'GT Racing', value: '$150K', status: 'pending', duration: '12 months' },
  { id: '5', rider: 'James Okafor', avatar: 'JO', sport: 'Rally', value: '$120K', status: 'active', duration: '18 months' },
]

const topRiders = [
  { name: 'Sofia Chen', avatar: 'SC', sport: 'MotoGP', score: 98, followers: '145K' },
  { name: 'Marco Rossi', avatar: 'MR', sport: 'Formula Racing', score: 96, followers: '124K' },
  { name: 'Akira Tanaka', avatar: 'AT', sport: 'Drift', score: 92, followers: '89K' },
  { name: 'Elena Hartmann', avatar: 'EH', sport: 'GT Racing', score: 90, followers: '67K' },
]

export default function CompaniesPage() {
  const [tab, setTab] = useState<'overview' | 'recruit' | 'deals' | 'analytics'>('overview')

  return (
    <div className="min-h-screen bg-black pt-20 pb-12">

      <div className="page-container relative">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="section-title text-white">
              <span className="text-white">Company</span> Dashboard
            </h1>
            <p className="section-subtitle">Recruit talent, manage sponsorships, track ROI</p>
          </div>
          <button className="btn-primary !px-5 !py-2.5 !text-xs">New Campaign</button>
        </div>

        <div className="flex gap-3 mb-8 overflow-x-auto">
          {[
            { id: 'overview', label: 'Overview' },
            { id: 'recruit', label: 'Recruit Talent' },
            { id: 'deals', label: 'Sponsorships' },
            { id: 'analytics', label: 'Analytics' },
          ].map((t) => (
            <button key={t.id} onClick={() => setTab(t.id as typeof tab)}
              className={`px-5 py-2.5 rounded-lg text-xs font-semibold uppercase tracking-wider whitespace-nowrap transition-all ${
                tab === t.id ? 'bg-white/[0.06] text-white border border-white/20'
                : 'bg-white/5 text-white/30 border border-white/10'
              }`}>{t.label}</button>
          ))}
        </div>

        <div className="grid lg:grid-cols-3 gap-6 mb-8">
          {[
            { label: 'Active Sponsorships', value: '12', sub: '+2 this month' },
            { label: 'Total Investment', value: '$1.2M', sub: 'Across 5 riders' },
            { label: 'ROI', value: '+184%', sub: 'Engagement growth' },
          ].map((s) => (
            <div key={s.label} className="glass-card">
              <p className="text-sm text-white/40 mb-1">{s.label}</p>
              <p className="text-3xl font-bold font-mono text-white">{s.value}</p>
              <p className="text-xs text-white/30 mt-1">{s.sub}</p>
            </div>
          ))}
        </div>

        {tab === 'overview' && (
          <>
            <div className="grid lg:grid-cols-3 gap-6 mb-8">
              <div className="lg:col-span-2">
                <div className="glass-card">
                  <h3 className="text-sm font-semibold text-white uppercase tracking-wider mb-4">Top Talent Match</h3>
                  <div className="space-y-3">
                    {topRiders.map((r) => (
                      <div key={r.name} className="flex items-center gap-4 p-3 rounded-lg bg-white/[0.02] hover:bg-white/[0.05] transition-colors">
                        <div className="w-12 h-12 rounded-full bg-white flex items-center justify-center text-sm font-bold text-black shrink-0">{r.avatar}</div>
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-semibold text-white">{r.name}</p>
                          <p className="text-xs text-white/40">{r.sport} · {r.followers} followers</p>
                        </div>
                        <div className="text-right">
                          <p className="text-sm font-bold font-mono text-white">{r.score}/100</p>
                          <p className="text-[10px] text-white/30">Match Score</p>
                        </div>
                        <button className="btn-primary !px-3 !py-1.5 !text-[10px]">Reach Out</button>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
              <div>
                <div className="glass-card mb-6">
                  <h3 className="text-sm font-semibold text-white uppercase tracking-wider mb-4">Quick Actions</h3>
                  <div className="space-y-2">
                    {['Post Recruitment', 'Browse Talent', 'View Analytics', 'Manage Campaign'].map((a) => (
                      <button key={a} className="w-full text-left px-4 py-2.5 rounded-lg bg-white/[0.02] hover:bg-white/[0.05] text-sm text-white/60 hover:text-white transition-colors">{a}</button>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </>
        )}

        {tab === 'deals' && (
          <div className="glass-card">
            <h3 className="text-sm font-semibold text-white uppercase tracking-wider mb-4">Sponsorship Deals</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-xs text-white/30 uppercase tracking-wider border-b border-white/[0.06]">
                    <th className="text-left py-3 font-semibold">Rider</th>
                    <th className="text-left py-3 font-semibold">Sport</th>
                    <th className="text-left py-3 font-semibold">Value</th>
                    <th className="text-left py-3 font-semibold">Duration</th>
                    <th className="text-left py-3 font-semibold">Status</th>
                    <th className="text-right py-3 font-semibold">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {DEALS.map((d) => (
                    <tr key={d.id} className="border-b border-[rgba(255,255,255,0.03)] hover:bg-white/[0.02]">
                      <td className="py-3">
                        <div className="flex items-center gap-3">
                          <div className="w-8 h-8 rounded-full bg-white flex items-center justify-center text-xs font-bold text-black">{d.avatar}</div>
                          <span className="text-white font-medium">{d.rider}</span>
                        </div>
                      </td>
                      <td className="text-white/60">{d.sport}</td>
                      <td className="text-white font-mono font-semibold">{d.value}</td>
                      <td className="text-white/60">{d.duration}</td>
                      <td>
                        <span className={`inline-flex items-center px-2.5 py-1 rounded-full text-[10px] font-semibold uppercase tracking-wider ${
                          d.status === 'active' ? 'bg-white/[0.06] text-white/80 border border-white/[0.12]' :
                          d.status === 'pending' ? 'bg-white/[0.06] text-white/60 border border-white/[0.12]' :
                          'bg-white/[0.06] text-white border border-white/[0.12]'
                        }`}>{d.status}</span>
                      </td>
                      <td className="text-right">
                        <button className="text-xs text-white/40 hover:text-white">Manage</button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {tab === 'recruit' && (
          <div className="glass-card">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-sm font-semibold text-white uppercase tracking-wider">Discover Talent</h3>
              <div className="flex gap-2">
                {['All Sports', 'Top Rated', 'Available'].map((f) => (
                  <button key={f} className="text-xs px-3 py-1.5 rounded bg-white/5 text-white/40 hover:text-white/60">{f}</button>
                ))}
              </div>
            </div>
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
              {topRiders.concat(topRiders).slice(0, 6).map((r, i) => (
                <div key={i} className="p-4 rounded-xl bg-white/[0.02] hover:bg-white/[0.05] transition-colors">
                  <div className="flex items-center gap-3 mb-3">
                    <div className="w-10 h-10 rounded-full bg-white flex items-center justify-center text-xs font-bold text-black">{r.avatar}</div>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-semibold text-white">{r.name}</p>
                      <p className="text-xs text-white/40">{r.sport}</p>
                    </div>
                  </div>
                  <div className="flex items-center justify-between mb-3">
                    <span className="text-xs text-white/30">{r.followers} followers</span>
                    <span className="text-xs font-mono font-bold text-white">{r.score}/100</span>
                  </div>
                  <div className="progress-bar">
                    <div className="progress-bar-fill" style={{ width: `${r.score}%` }} />
                  </div>
                  <button className="btn-primary w-full !mt-3 !py-1.5 !text-[10px]">Initiate Contact</button>
                </div>
              ))}
            </div>
          </div>
        )}

        {tab === 'analytics' && (
          <div className="grid lg:grid-cols-2 gap-6">
            <div className="glass-card">
              <h3 className="text-sm font-semibold text-white uppercase tracking-wider mb-4">Sponsorship ROI</h3>
              <div className="space-y-4">
                {[80, 65, 90, 75, 85].map((val, i) => (
                  <div key={i}>
                    <div className="flex justify-between text-xs mb-1">
                      <span className="text-white/60">Campaign {i + 1}</span>
                      <span className="text-white font-mono">{val}%</span>
                    </div>
                    <div className="progress-bar">
                      <div className="progress-bar-fill" style={{ width: `${val}%` }} />
                    </div>
                  </div>
                ))}
              </div>
            </div>
            <div className="glass-card">
              <h3 className="text-sm font-semibold text-white uppercase tracking-wider mb-4">Audience Demographics</h3>
              <div className="space-y-3">
                {[
                  { label: '18-24', pct: 35 },
                  { label: '25-34', pct: 42 },
                  { label: '35-44', pct: 15 },
                  { label: '45+', pct: 8 },
                ].map((d) => (
                  <div key={d.label}>
                    <div className="flex justify-between text-xs mb-1">
                      <span className="text-white/60">{d.label}</span>
                      <span className="text-white/60 font-mono">{d.pct}%</span>
                    </div>
                    <div className="h-2 rounded-full bg-white/5 overflow-hidden">
                      <div className="h-full rounded-full bg-white/40 transition-all" style={{ width: `${d.pct}%` }} />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
