'use client'

import { AreaChart, Area, XAxis, YAxis, ResponsiveContainer, Tooltip } from 'recharts'

const lapData = [
  { lap: 1, time: 142.3, braking: 8.2, speed: 285 },
  { lap: 2, time: 141.1, braking: 7.8, speed: 289 },
  { lap: 3, time: 140.5, braking: 7.5, speed: 292 },
  { lap: 4, time: 139.8, braking: 7.3, speed: 294 },
  { lap: 5, time: 140.2, braking: 7.6, speed: 291 },
  { lap: 6, time: 139.1, braking: 7.1, speed: 296 },
  { lap: 7, time: 138.7, braking: 6.9, speed: 298 },
  { lap: 8, time: 138.2, braking: 6.7, speed: 299 },
]

const sessions = [
  { track: 'Spa-Francorchamps', laps: 12, best: '2:18.2', date: '2025-06-14', aiScore: 94 },
  { track: 'Nürburgring Nordschleife', laps: 5, best: '6:52.1', date: '2025-06-10', aiScore: 91 },
  { track: 'Monza', laps: 15, best: '1:42.8', date: '2025-06-05', aiScore: 88 },
  { track: 'Suzuka', laps: 8, best: '2:04.5', date: '2025-05-28', aiScore: 86 },
]

export default function TelemetryPage() {
  return (
    <div className="space-y-8 max-w-6xl">
      <h1 className="text-3xl font-black text-white tracking-tight">Telemetry Dashboard</h1>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: 'Best Lap', value: '1:38.2', sub: 'Spa - Sector 3' },
          { label: 'Avg Speed', value: '293 km/h', sub: '+12 km/h vs last month' },
          { label: 'AI Score', value: '94', sub: 'Top 5% of riders' },
          { label: 'Braking Eff.', value: '96.3%', sub: 'Optimal threshold' },
        ].map((s) => (
          <div key={s.label} className="glass-card !p-4">
            <div className="text-[10px] uppercase tracking-widest text-white/30">{s.label}</div>
            <div className="text-xl font-bold text-white mt-1">{s.value}</div>
            <div className="text-[10px] text-white/25 mt-0.5">{s.sub}</div>
          </div>
        ))}
      </div>

      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Session Comparison · Spa-Francorchamps</h3>
        <ResponsiveContainer width="100%" height={250}>
          <AreaChart data={lapData}>
            <defs>
              <linearGradient id="lapGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="white" stopOpacity={0.2}/><stop offset="100%" stopColor="white" stopOpacity={0}/></linearGradient>
            </defs>
            <XAxis dataKey="lap" stroke="#ffffff20" tick={{ fill: '#ffffff40', fontSize: 11 }} label={{ value: 'Lap', fill: '#ffffff40', fontSize: 11, position: 'bottom' }} />
            <YAxis stroke="#ffffff20" tick={{ fill: '#ffffff40', fontSize: 11 }} domain={[135, 145]} label={{ value: 'Time (s)', fill: '#ffffff40', fontSize: 11, angle: -90, position: 'left' }} />
            <Tooltip contentStyle={{ background: '#111', border: '1px solid #ffffff20', borderRadius: 8, color: '#fff' }} />
            <Area type="monotone" dataKey="time" stroke="white" fill="url(#lapGrad)" strokeWidth={2} dot={{ fill: 'white', r: 3 }} />
          </AreaChart>
        </ResponsiveContainer>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="glass-card !p-6">
          <h3 className="text-sm font-semibold text-white mb-4">AI Telemetry Analysis</h3>
          <div className="space-y-4">
            <div><div className="flex justify-between text-xs text-white/50 mb-1"><span>Braking Consistency</span><span>94%</span></div><div className="h-1.5 bg-white/10 rounded"><div className="h-full w-[94%] bg-white rounded" /></div></div>
            <div><div className="flex justify-between text-xs text-white/50 mb-1"><span>Corner Entry Speed</span><span>88%</span></div><div className="h-1.5 bg-white/10 rounded"><div className="h-full w-[88%] bg-white rounded" /></div></div>
            <div><div className="flex justify-between text-xs text-white/50 mb-1"><span>Acceleration Out</span><span>92%</span></div><div className="h-1.5 bg-white/10 rounded"><div className="h-full w-[92%] bg-white rounded" /></div></div>
            <div><div className="flex justify-between text-xs text-white/50 mb-1"><span>Racing Line Precision</span><span>90%</span></div><div className="h-1.5 bg-white/10 rounded"><div className="h-full w-[90%] bg-white rounded" /></div></div>
            <div><div className="flex justify-between text-xs text-white/50 mb-1"><span>Reaction Time</span><span>86%</span></div><div className="h-1.5 bg-white/10 rounded"><div className="h-full w-[86%] bg-white rounded" /></div></div>
          </div>
        </div>
        <div className="glass-card !p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Recommendations</h3>
          <div className="space-y-3">
            {[
              'Brake 15m earlier at La Source — losing 0.3s on exit',
              'Higher apex speed at Eau Rouge — carry 8 km/h more',
              'Trail brake later into Bus Stop — gain 0.2s',
              'Smooth throttle application at Pouhon — reduce oversteer',
            ].map((r, i) => (
              <div key={i} className="flex items-start gap-2 p-2 rounded bg-white/[0.03]">
                <span className="text-white/30 text-xs mt-0.5">#{i + 1}</span>
                <span className="text-xs text-white/70">{r}</span>
              </div>
            ))}
          </div>
          <h3 className="text-sm font-semibold text-white mt-6 mb-3">Recent Sessions</h3>
          <div className="space-y-2">
            {sessions.map((s) => (
              <div key={s.track} className="flex items-center justify-between p-2 rounded bg-white/[0.03]">
                <div>
                  <div className="text-xs text-white font-medium">{s.track}</div>
                  <div className="text-[10px] text-white/30">{s.laps} laps · Best {s.best}</div>
                </div>
                <div className="text-right">
                  <div className="text-xs text-white/70">AI {s.aiScore}</div>
                  <div className="text-[10px] text-white/20">{s.date}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
