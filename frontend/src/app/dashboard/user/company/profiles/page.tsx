'use client'

const saved = [
  { name: 'Maxime R.', category: 'GT Racing', score: 96, savedDate: '2025-06-10', notes: 'Strong candidate for GT program' },
  { name: 'Sarah K.', category: 'Drift', score: 91, savedDate: '2025-06-08', notes: 'Perfect for upcoming drift campaign' },
]

export default function ProfilesPage() {
  return (
    <div className="space-y-8 max-w-7xl">
      <h1 className="text-3xl font-black text-white tracking-tight">Saved Rider Profiles</h1>
      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Rider Professional Profile Preview</h3>
        <div className="flex items-start gap-6 p-6 rounded-xl bg-white/[0.03] border border-white/10">
          <div className="w-20 h-20 rounded-2xl bg-white/10 flex items-center justify-center text-2xl border border-white/10 shrink-0">🇫🇷</div>
          <div className="flex-1">
            <div className="flex items-center gap-3">
              <h2 className="text-xl font-bold text-white">Maxime R.</h2>
              <span className="px-3 py-0.5 rounded-full text-[9px] font-bold uppercase bg-white/10 text-white">GT Racing · Score 96</span>
              <span className="px-3 py-0.5 rounded-full text-[9px] font-bold uppercase bg-green-500/20 text-green-400">Online</span>
            </div>
            <p className="text-sm text-white/40 mt-2">Professional GT racing athlete with 8 years experience. Specializes in endurance racing and sim racing.</p>
            <div className="grid grid-cols-4 gap-4 mt-4">
              {[
                { label: 'Followers', value: '45.2K' },
                { label: 'Views', value: '2.1M' },
                { label: 'Engagement', value: '12.4%' },
                { label: 'Rider Score', value: '96' },
              ].map((s) => (
                <div key={s.label}>
                  <div className="text-lg font-bold text-white">{s.value}</div>
                  <div className="text-[10px] text-white/30">{s.label}</div>
                </div>
              ))}
            </div>
            <div className="flex gap-2 mt-4">
              <button className="btn-primary !px-4 !py-2 !text-[10px]">Message</button>
              <button className="btn-primary !px-4 !py-2 !text-[10px]">Invite</button>
              <button className="btn-ghost !px-4 !py-2 !text-[10px]">View Full Profile</button>
              <button className="btn-ghost !px-4 !py-2 !text-[10px]">Download CV</button>
            </div>
          </div>
        </div>
      </div>
      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Saved Riders</h3>
        <div className="space-y-2">
          {saved.map((r) => (
            <div key={r.name} className="flex items-center gap-4 p-3 rounded-lg bg-white/[0.03] border border-white/5">
              <div className="w-10 h-10 rounded-full bg-white/10 flex items-center justify-center text-sm">🏁</div>
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-2">
                  <span className="text-sm font-medium text-white">{r.name}</span>
                  <span className="text-[10px] text-white/30">{r.category}</span>
                  <span className="text-[10px] text-white/50">Score: {r.score}</span>
                </div>
                <div className="text-xs text-white/30 mt-0.5">{r.notes}</div>
              </div>
              <span className="text-[10px] text-white/30">Saved {r.savedDate}</span>
              <button className="btn-ghost !px-3 !py-1 !text-[10px]">View</button>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
