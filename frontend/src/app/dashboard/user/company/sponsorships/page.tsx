'use client'

const activeSponsorships = [
  { rider: 'Maxime R.', amount: '$250K', term: 'Annual', type: 'Primary', status: 'active', start: '2025-01-01', roi: '156%' },
  { rider: 'Sarah K.', amount: '$50K', term: '6 months', type: 'Product', status: 'active', start: '2025-03-01', roi: '89%' },
]

const pending = [
  { rider: 'Alex T.', amount: '$120K', term: 'Annual', type: 'Primary', status: 'pending', submitted: '2025-06-10' },
]

export default function SponsorshipsPage() {
  return (
    <div className="space-y-8 max-w-6xl">
      <h1 className="text-3xl font-black text-white tracking-tight">Sponsorship Management</h1>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: 'Active Sponsorships', value: '18', sub: '$4.2M total' },
          { label: 'Pending Offers', value: '5', sub: '$890K pending' },
          { label: 'Avg ROI', value: '124%', sub: '+18% vs last year' },
          { label: 'Campaigns Active', value: '12', sub: '4 launching soon' },
        ].map((s) => (
          <div key={s.label} className="glass-card !p-4">
            <div className="text-[10px] uppercase tracking-widest text-white/30">{s.label}</div>
            <div className="text-xl font-bold text-white mt-1">{s.value}</div>
            <div className="text-[10px] text-white/25 mt-0.5">{s.sub}</div>
          </div>
        ))}
      </div>
      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Create Sponsorship Offer</h3>
        <div className="grid md:grid-cols-4 gap-4">
          <input className="input-futuristic" placeholder="Rider name" />
          <input className="input-futuristic" placeholder="Amount" />
          <select className="input-futuristic"><option>Term</option><option>3 months</option><option>6 months</option><option>Annual</option></select>
          <select className="input-futuristic"><option>Type</option><option>Primary</option><option>Product</option><option>Apparel</option><option>Technology</option></select>
        </div>
        <div className="mt-4">
          <textarea className="input-futuristic min-h-[80px] resize-none" placeholder="Contract terms, deliverables, exclusivity clauses..." />
        </div>
        <div className="flex items-center gap-3 mt-4">
          <button className="btn-primary !px-6 !py-2.5 !text-xs">Send Offer</button>
          <span className="text-[10px] text-white/30">Digital contract with e-signature</span>
        </div>
      </div>
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="glass-card !p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Active Sponsorships</h3>
          <div className="space-y-3">
            {activeSponsorships.map((s) => (
              <div key={s.rider} className="p-4 rounded-lg bg-white/[0.03] border border-white/5">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-full bg-white/10 flex items-center justify-center">🏁</div>
                    <div>
                      <h4 className="text-sm font-bold text-white">{s.rider}</h4>
                      <div className="text-[10px] text-white/30">{s.type} · {s.term}</div>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-sm font-bold text-white">{s.amount}</div>
                    <div className="text-[10px] text-green-400">ROI {s.roi}</div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
        <div className="glass-card !p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Pending Offers</h3>
          <div className="space-y-3">
            {pending.map((s) => (
              <div key={s.rider} className="p-4 rounded-lg bg-white/[0.03] border border-white/5">
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="text-sm font-bold text-white">{s.rider}</h4>
                    <div className="text-[10px] text-white/30">{s.type} · {s.term}</div>
                  </div>
                  <div className="text-right">
                    <div className="text-sm font-bold text-white">{s.amount}</div>
                    <div className="text-[10px] text-white/30">Sent {s.submitted}</div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
