'use client'

const offers = [
  { company: 'Red Bull Racing', amount: '$250K', term: 'Annual', type: 'Primary Sponsor', score: 95, status: 'pending' },
  { company: 'Monster Energy', amount: '$50K', term: '6 months', type: 'Product Sponsor', score: 82, status: 'pending' },
  { company: 'Puma Motorsport', amount: '$30K', term: 'Annual', type: 'Apparel', score: 78, status: 'negotiating' },
]

const applications = [
  { company: 'Ferrari GT', status: 'under review', date: '2025-06-10' },
  { company: 'Alpine Racing', status: 'submitted', date: '2025-06-05' },
]

export default function SponsorshipPage() {
  return (
    <div className="space-y-8 max-w-5xl">
      <h1 className="text-3xl font-black text-white tracking-tight">Sponsorship Center</h1>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: 'Sponsorship Score', value: '87', sub: 'Top 10% match rate' },
          { label: 'Active Offers', value: '3', sub: '$330K total value' },
          { label: 'Conversion Rate', value: '34%', sub: '+8% this quarter' },
          { label: 'Brand Value', value: '$1.2M', sub: 'Estimated annual' },
        ].map((s) => (
          <div key={s.label} className="glass-card !p-4">
            <div className="text-[10px] uppercase tracking-widest text-white/30">{s.label}</div>
            <div className="text-xl font-bold text-white mt-1">{s.value}</div>
            <div className="text-[10px] text-white/25 mt-0.5">{s.sub}</div>
          </div>
        ))}
      </div>

      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Active Sponsorship Offers</h3>
        <div className="space-y-3">
          {offers.map((o) => (
            <div key={o.company} className="flex items-center gap-4 p-4 rounded-lg bg-white/[0.03] border border-white/5">
              <div className="w-12 h-12 rounded-xl bg-white/[0.05] flex items-center justify-center text-lg border border-white/10 shrink-0">{o.company.charAt(0)}</div>
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-2">
                  <h4 className="text-sm font-bold text-white">{o.company}</h4>
                  <span className="px-2 py-0.5 rounded text-[9px] font-semibold uppercase bg-white/10 text-white/70">{o.type}</span>
                  <span className={`px-2 py-0.5 rounded text-[9px] font-semibold uppercase ${
                    o.status === 'pending' ? 'bg-yellow-500/20 text-yellow-400' : 'bg-blue-500/20 text-blue-400'
                  }`}>{o.status}</span>
                </div>
                <div className="flex items-center gap-3 mt-1 text-xs text-white/30">
                  <span>{o.amount}</span>
                  <span>{o.term}</span>
                  <span>Match: {o.score}%</span>
                </div>
              </div>
              <div className="flex gap-2">
                <button className="btn-primary !px-4 !py-1.5 !text-[10px]">Accept</button>
                <button className="btn-ghost !px-4 !py-1.5 !text-[10px]">Details</button>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="glass-card !p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Applications</h3>
          {applications.map((a) => (
            <div key={a.company} className="flex items-center justify-between p-3 rounded-lg bg-white/[0.03] border border-white/5 mb-2">
              <div>
                <div className="text-sm text-white font-medium">{a.company}</div>
                <div className="text-[10px] text-white/30">{a.date}</div>
              </div>
              <span className="text-[10px] uppercase text-white/50">{a.status}</span>
            </div>
          ))}
        </div>
        <div className="glass-card !p-6">
          <h3 className="text-sm font-semibold text-white mb-4">AI Match Recommendations</h3>
          <div className="space-y-3">
            {[
              { company: 'Mercedes-AMG', match: 93, reason: 'GT racing background aligns perfectly' },
              { company: 'Honda Racing', match: 88, reason: 'Strong sim racing to real-world transition' },
              { company: 'Shell Helix', match: 85, reason: 'High engagement in automotive content' },
            ].map((r) => (
              <div key={r.company} className="flex items-center gap-3 p-3 rounded bg-white/[0.03]">
                <div className="text-lg font-black text-white/30">{r.match}%</div>
                <div>
                  <div className="text-sm text-white font-medium">{r.company}</div>
                  <div className="text-xs text-white/30">{r.reason}</div>
                </div>
                <button className="ml-auto btn-ghost !px-3 !py-1 !text-[10px]">Apply</button>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
