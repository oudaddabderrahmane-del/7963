'use client'

const stats = [
  { label: 'Active Campaigns', value: '12', sub: '3 in progress', trend: '+2' },
  { label: 'Riders Scouted', value: '847', sub: '+124 this month', trend: '+17%' },
  { label: 'Recruitment Pipeline', value: '23', sub: '8 advanced stage', trend: '+5' },
  { label: 'Sponsorships Active', value: '18', sub: '$4.2M total value', trend: '+12%' },
  { label: 'Messages', value: '156', sub: '34 unread', trend: 'New' },
  { label: 'AI Matches', value: '42', sub: '12 high priority', trend: 'New' },
]

const pipeline = [
  { rider: 'Maxime R.', category: 'GT Racing', score: 96, stage: 'Interview', status: 'hot' },
  { rider: 'Sarah K.', category: 'Drift', score: 91, stage: 'Contacted', status: 'warm' },
  { rider: 'Alex T.', category: 'Sim Racing', score: 88, stage: 'Applied', status: 'new' },
  { rider: 'Lucas M.', category: 'MotoGP', score: 94, stage: 'Negotiation', status: 'hot' },
]

export default function CompanyDashboardHome() {
  return (
    <div className="space-y-8 max-w-7xl">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-black text-white tracking-tight">Company Dashboard</h1>
          <p className="text-white/35 text-sm mt-1">Manage talent, sponsorships, and campaigns</p>
        </div>
        <span className="px-3 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider bg-white/10 text-white border border-white/20">Enterprise Plan</span>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
        {stats.map((s) => (
          <div key={s.label} className="glass-card !p-4">
            <div className="text-[10px] uppercase tracking-widest text-white/30 mb-1">{s.label}</div>
            <div className="text-2xl font-bold text-white">{s.value}</div>
            <div className="flex items-center justify-between mt-1">
              <span className="text-[10px] text-white/25 truncate">{s.sub}</span>
              <span className="text-[10px] font-semibold text-white/70">{s.trend}</span>
            </div>
          </div>
        ))}
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="glass-card !p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Recruitment Pipeline</h3>
          <div className="space-y-2">
            {pipeline.map((p) => (
              <div key={p.rider} className="flex items-center gap-4 p-3 rounded-lg bg-white/[0.03] border border-transparent hover:border-white/10 transition-colors">
                <div className={`w-2 h-2 rounded-full shrink-0 ${p.status === 'hot' ? 'bg-white' : p.status === 'warm' ? 'bg-white/60' : 'bg-white/30'}`} />
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-medium text-white">{p.rider}</span>
                    <span className="text-[10px] text-white/30">{p.category}</span>
                  </div>
                  <div className="text-xs text-white/40">Score: {p.score} · Stage: {p.stage}</div>
                </div>
                <button className="btn-ghost !px-3 !py-1 !text-[10px]">View</button>
              </div>
            ))}
          </div>
        </div>
        <div className="glass-card !p-6">
          <h3 className="text-sm font-semibold text-white mb-4">AI Suggestions</h3>
          <div className="space-y-3">
            {[
              { title: 'Contact Sarah K. - Drift specialist', desc: '92% match for your upcoming campaign', time: '1 hour ago' },
              { title: 'New rising talent in GT Racing', desc: 'Alex Chen gained 15K followers this week', time: '3 hours ago' },
              { title: 'Renew sponsorship with Maxime R.', desc: 'Engagement up 34% - ideal retention candidate', time: '5 hours ago' },
              { title: 'Market trend alert: Sim Racing up 45%', desc: 'Consider expanding recruitment in this category', time: '1 day ago' },
            ].map((r, i) => (
              <div key={i} className="flex items-start gap-3 p-3 rounded bg-white/[0.03]">
                <span className="text-white/30 text-xs mt-0.5">✦</span>
                <div className="min-w-0">
                  <div className="text-sm text-white font-medium">{r.title}</div>
                  <div className="text-xs text-white/30 mt-0.5">{r.desc}</div>
                  <div className="text-[10px] text-white/20 mt-1">{r.time}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
