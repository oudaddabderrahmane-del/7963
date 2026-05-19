'use client'

import { AreaChart, Area, BarChart, Bar, XAxis, YAxis, ResponsiveContainer, Tooltip } from 'recharts'

const scoreData = [
  { month: 'Jan', score: 72, avg: 65 },
  { month: 'Feb', score: 78, avg: 66 },
  { month: 'Mar', score: 85, avg: 68 },
  { month: 'Apr', score: 82, avg: 67 },
  { month: 'May', score: 90, avg: 69 },
  { month: 'Jun', score: 94, avg: 70 },
]

const followers = [
  { month: 'Jan', followers: 1200 },
  { month: 'Feb', followers: 1850 },
  { month: 'Mar', followers: 2400 },
  { month: 'Apr', followers: 3100 },
  { month: 'May', followers: 4200 },
  { month: 'Jun', followers: 5800 },
]

const stats = [
  { label: 'Rider Score', value: '94', sub: 'Top 3% globally', trend: '+12' },
  { label: 'Sponsorship Score', value: '87', sub: 'Strong match potential', trend: '+8' },
  { label: 'Total Views', value: '1.2M', sub: '+340K this month', trend: '+28%' },
  { label: 'Engagement Rate', value: '8.4%', sub: 'Above category avg', trend: '+2.1%' },
  { label: 'Followers', value: '5,834', sub: '+1,612 this month', trend: '+38%' },
  { label: 'Telemetry Sessions', value: '247', sub: '12 this week', trend: '+15' },
]

export default function RiderDashboardHome() {
  return (
    <div className="space-y-8 max-w-7xl">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-black text-white tracking-tight">Rider Dashboard</h1>
          <p className="text-white/35 text-sm mt-1">Your performance at a glance</p>
        </div>
        <div className="flex items-center gap-3">
          <span className="px-3 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider bg-white/10 text-white border border-white/20">Gold Status</span>
          <span className="px-3 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider bg-white/5 text-white/60 border border-white/10">#42 Global</span>
        </div>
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
          <h3 className="text-sm font-semibold text-white mb-4">Rider Score Progression</h3>
          <ResponsiveContainer width="100%" height={250}>
            <AreaChart data={scoreData}>
              <defs>
                <linearGradient id="scoreGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="white" stopOpacity={0.3}/><stop offset="100%" stopColor="white" stopOpacity={0}/></linearGradient>
              </defs>
              <XAxis dataKey="month" stroke="#ffffff20" tick={{ fill: '#ffffff40', fontSize: 11 }} />
              <YAxis stroke="#ffffff20" tick={{ fill: '#ffffff40', fontSize: 11 }} domain={[0, 100]} />
              <Tooltip contentStyle={{ background: '#111', border: '1px solid #ffffff20', borderRadius: 8, color: '#fff' }} />
              <Area type="monotone" dataKey="avg" stroke="#ffffff20" fill="none" dot={false} />
              <Area type="monotone" dataKey="score" stroke="white" fill="url(#scoreGrad)" strokeWidth={2} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
        <div className="glass-card !p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Follower Growth</h3>
          <ResponsiveContainer width="100%" height={250}>
            <AreaChart data={followers}>
              <defs>
                <linearGradient id="followerGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="white" stopOpacity={0.3}/><stop offset="100%" stopColor="white" stopOpacity={0}/></linearGradient>
              </defs>
              <XAxis dataKey="month" stroke="#ffffff20" tick={{ fill: '#ffffff40', fontSize: 11 }} />
              <YAxis stroke="#ffffff20" tick={{ fill: '#ffffff40', fontSize: 11 }} />
              <Tooltip contentStyle={{ background: '#111', border: '1px solid #ffffff20', borderRadius: 8, color: '#fff' }} />
              <Area type="monotone" dataKey="followers" stroke="white" fill="url(#followerGrad)" strokeWidth={2} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        <div className="glass-card !p-5 lg:col-span-2">
          <h3 className="text-sm font-semibold text-white mb-4">AI Recommendations</h3>
          <div className="space-y-3">
            {[
              { title: 'Post a short from your latest lap', desc: 'Your telemetry session #247 has high engagement potential', time: '2 min ago' },
              { title: 'Apply to Red Bull sponsorship', desc: 'You match 92% of their requirements for GT riders', time: '1 hour ago' },
              { title: 'Optimize your rider profile', desc: 'Adding your 2025 championship would increase visibility', time: '3 hours ago' },
              { title: 'Go live this weekend', desc: 'Your viewers are most active Sat 8PM - engagement predicted +45%', time: '1 day ago' },
            ].map((r, i) => (
              <div key={i} className="flex items-start gap-3 p-3 rounded-lg bg-white/[0.03] border border-white/5 hover:bg-white/[0.06] transition-colors">
                <div className="w-8 h-8 rounded-full bg-white/10 flex items-center justify-center text-xs text-white shrink-0">AI</div>
                <div className="min-w-0">
                  <div className="text-sm font-medium text-white">{r.title}</div>
                  <div className="text-xs text-white/30 mt-0.5">{r.desc}</div>
                  <div className="text-[10px] text-white/20 mt-1">{r.time}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
        <div className="glass-card !p-5">
          <h3 className="text-sm font-semibold text-white mb-4">Recent Activity</h3>
          <div className="space-y-3">
            {[
              { action: 'New follower', detail: 'Red Bull Racing', time: '5 min ago' },
              { action: 'Telemetry uploaded', detail: 'Lap #247 - Spa Francorchamps', time: '15 min ago' },
              { action: 'Sponsorship offer', detail: 'Monster Energy - $50K', time: '2 hours ago' },
              { action: 'Ranking updated', detail: '#42 Global (+3 positions)', time: '1 day ago' },
              { action: 'Post published', detail: 'Behind the scenes at garage', time: '2 days ago' },
            ].map((a, i) => (
              <div key={i} className="flex items-center gap-3">
                <div className="w-2 h-2 rounded-full bg-white/30 shrink-0" />
                <div className="min-w-0">
                  <div className="text-sm text-white/70">{a.action}</div>
                  <div className="text-[10px] text-white/25 truncate">{a.detail}</div>
                </div>
                <span className="text-[10px] text-white/20 ml-auto shrink-0">{a.time}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
