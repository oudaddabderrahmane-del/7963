'use client'

const jobs = [
  { title: 'GT Racing Driver', category: 'GT Racing', applicants: 12, status: 'active', salary: '$150K-$250K', type: 'Full-time' },
  { title: 'Sim Racing Content Creator', category: 'Sim Racing', applicants: 8, status: 'active', salary: '$80K-$120K', type: 'Contract' },
  { title: 'Drift Team Member', category: 'Drift', applicants: 5, status: 'draft', salary: '$100K-$180K', type: 'Full-time' },
]

const applications = [
  { rider: 'Maxime R.', position: 'GT Racing Driver', score: 96, stage: 'Interview', date: '2025-06-12' },
  { rider: 'Alex T.', position: 'Sim Racing Creator', score: 88, stage: 'Review', date: '2025-06-10' },
]

export default function RecruitmentPage() {
  return (
    <div className="space-y-8 max-w-6xl">
      <h1 className="text-3xl font-black text-white tracking-tight">Recruitment Center</h1>
      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Create Position</h3>
        <div className="grid md:grid-cols-3 gap-4">
          <input className="input-futuristic" placeholder="Position title" />
          <select className="input-futuristic"><option>Category</option><option>GT Racing</option><option>Drift</option><option>Sim Racing</option><option>MotoGP</option></select>
          <select className="input-futuristic"><option>Contract type</option><option>Full-time</option><option>Part-time</option><option>Contract</option></select>
          <input className="input-futuristic" placeholder="Salary range" />
          <div className="col-span-2 flex gap-3">
            <input className="input-futuristic flex-1" placeholder="Requirements, description..." />
            <button className="btn-primary !px-6 !text-xs">Post Position</button>
          </div>
        </div>
      </div>
      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Active Positions</h3>
        <div className="space-y-2">
          {jobs.map((j) => (
            <div key={j.title} className="flex items-center justify-between p-4 rounded-lg bg-white/[0.03] border border-white/5">
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-bold text-white">{j.title}</span>
                  <span className="px-2 py-0.5 rounded text-[9px] font-semibold uppercase bg-white/10 text-white/70">{j.type}</span>
                </div>
                <div className="flex items-center gap-3 text-xs text-white/30 mt-1">
                  <span>{j.category}</span>
                  <span>{j.salary}</span>
                  <span>{j.applicants} applicants</span>
                </div>
              </div>
              <span className={`px-3 py-1 rounded text-[10px] font-semibold uppercase ${
                j.status === 'active' ? 'bg-green-500/20 text-green-400' : 'bg-white/10 text-white/50'
              }`}>{j.status}</span>
            </div>
          ))}
        </div>
      </div>
      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Applications Pipeline</h3>
        <div className="space-y-2">
          {applications.map((a) => (
            <div key={a.rider} className="flex items-center gap-4 p-3 rounded-lg bg-white/[0.03] border border-white/5">
              <div className="w-10 h-10 rounded-full bg-white/10 flex items-center justify-center text-sm">🏁</div>
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-2">
                  <span className="text-sm font-medium text-white">{a.rider}</span>
                  <span className="text-[10px] text-white/30">{a.position}</span>
                </div>
                <div className="text-xs text-white/40 mt-0.5">Score: {a.score} · Stage: {a.stage}</div>
              </div>
              <span className="text-[10px] text-white/30">{a.date}</span>
              <div className="flex gap-2">
                <button className="btn-primary !px-3 !py-1 !text-[10px]">Advance</button>
                <button className="btn-ghost !px-3 !py-1 !text-[10px]">Message</button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
