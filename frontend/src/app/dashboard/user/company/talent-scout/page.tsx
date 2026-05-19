'use client'

const recommendations = [
  { name: 'Emma W.', category: 'GT Racing', score: 94, reason: 'Top 5% consistency score · Strong social engagement · Available for 2025 season', followers: '67K', trend: '+145%' },
  { name: 'Liam N.', category: 'Sim Racing', score: 92, reason: 'Rising star · 45K followers gained in 30 days · High telemetry activity', followers: '89K', trend: '+230%' },
  { name: 'Yuki T.', category: 'Drift', score: 91, reason: 'Championship winner · Perfect brand alignment · High sponsorship match', followers: '34K', trend: '+89%' },
  { name: 'Oliver B.', category: 'MotoGP', score: 89, reason: 'Young talent · 2x national champion · Strong content creator', followers: '156K', trend: '+67%' },
]

const predictions = [
  { rider: 'Emma W.', metric: 'Performance Score', current: 94, predicted: 97, confidence: 92 },
  { rider: 'Liam N.', metric: 'Follower Growth', current: '89K', predicted: '250K', confidence: 88 },
  { rider: 'Yuki T.', metric: 'Sponsorship Value', current: '$120K', predicted: '$450K', confidence: 85 },
]

export default function TalentScoutPage() {
  return (
    <div className="space-y-8 max-w-6xl">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-black text-white tracking-tight">AI Talent Scout</h1>
        <span className="px-3 py-1 rounded-full text-[10px] font-bold uppercase bg-white/10 text-white border border-white/20">Powered by AI</span>
      </div>

      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">AI Recommended Riders</h3>
        <div className="space-y-3">
          {recommendations.map((r) => (
            <div key={r.name} className="flex items-start gap-4 p-4 rounded-lg bg-white/[0.03] border border-white/5 hover:border-white/20 transition-colors">
              <div className="text-center w-12">
                <div className="text-2xl font-black text-white">{r.score}</div>
                <div className="text-[9px] text-white/30">Score</div>
              </div>
              <div className="w-12 h-12 rounded-full bg-white/10 flex items-center justify-center text-lg border border-white/10 shrink-0">🏁</div>
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-2">
                  <h4 className="text-base font-bold text-white">{r.name}</h4>
                  <span className="px-2 py-0.5 rounded text-[9px] font-semibold bg-white/10 text-white/70">{r.category}</span>
                  <span className="text-xs text-green-400">{r.trend}</span>
                </div>
                <p className="text-xs text-white/40 mt-1">{r.reason}</p>
                <div className="text-[10px] text-white/30 mt-1">{r.followers} followers</div>
              </div>
              <div className="flex gap-2">
                <button className="btn-primary !px-4 !py-1.5 !text-[10px]">Contact</button>
                <button className="btn-ghost !px-4 !py-1.5 !text-[10px]">Profile</button>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="glass-card !p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Performance Predictions</h3>
          <div className="space-y-4">
            {predictions.map((p) => (
              <div key={p.rider} className="p-3 rounded bg-white/[0.03]">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium text-white">{p.rider}</span>
                  <span className="text-[10px] text-white/30">{p.metric}</span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-sm text-white/50">Current: <strong className="text-white">{p.current}</strong></span>
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
                  <span className="text-sm text-green-400">Predicted: <strong>{p.predicted}</strong></span>
                </div>
                <div className="flex items-center gap-2 mt-2">
                  <div className="h-1.5 flex-1 bg-white/10 rounded"><div className="h-full w-[92%] bg-white rounded" /></div>
                  <span className="text-[10px] text-white/30">{p.confidence}% confidence</span>
                </div>
              </div>
            ))}
          </div>
        </div>
        <div className="glass-card !p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Scout Settings</h3>
          <div className="space-y-4">
            <div>
              <label className="text-xs uppercase tracking-widest text-white/35 mb-2 block">Target Categories</label>
              <div className="flex flex-wrap gap-2">
                {['GT Racing', 'Drift', 'Sim Racing', 'MotoGP', 'Rally', 'Motocross'].map((c) => (
                  <button key={c} className="px-3 py-1 rounded text-[10px] uppercase tracking-wider bg-white/10 text-white/70 border border-white/20 hover:bg-white/20 transition-colors">{c}</button>
                ))}
              </div>
            </div>
            <div>
              <label className="text-xs uppercase tracking-widest text-white/35 mb-2 block">Minimum Score</label>
              <input type="range" className="w-full" defaultValue={80} />
              <div className="flex justify-between text-[10px] text-white/30"><span>0</span><span>50</span><span>100</span></div>
            </div>
            <div className="flex items-center gap-3">
              <label className="flex items-center gap-2 text-xs text-white/50"><input type="checkbox" className="rounded border-white/20" defaultChecked /> Auto-scan new riders daily</label>
              <label className="flex items-center gap-2 text-xs text-white/50"><input type="checkbox" className="rounded border-white/20" defaultChecked /> Telemetry data required</label>
            </div>
            <button className="btn-primary !px-6 !py-2.5 !text-xs">Update Scout Settings</button>
          </div>
        </div>
      </div>
    </div>
  )
}
