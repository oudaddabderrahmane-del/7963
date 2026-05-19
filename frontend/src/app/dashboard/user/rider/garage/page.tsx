'use client'

const vehicles = [
  { name: 'BMW M4 CSL', type: 'Car', year: 2024, specs: '550hp · 0-100 3.4s · RWD', image: '▣' },
  { name: 'Ducati Panigale V4', type: 'Motorcycle', year: 2024, specs: '214hp · 300km/h · 172kg', image: '◈' },
  { name: 'Specialized S-Works Tarmac', type: 'Bicycle', year: 2025, specs: '6.7kg · Carbon · Disc', image: '◇' },
  { name: 'Simucube 2 Pro Rig', type: 'Sim Setup', year: 2024, specs: 'Direct Drive · 32Nm · VR Ready', image: '▣' },
]

export default function GaragePage() {
  return (
    <div className="space-y-8 max-w-5xl">
      <h1 className="text-3xl font-black text-white tracking-tight">Garage</h1>
      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Add Vehicle</h3>
        <div className="grid md:grid-cols-3 gap-4">
          <input className="input-futuristic" placeholder="Brand" />
          <input className="input-futuristic" placeholder="Model" />
          <select className="input-futuristic"><option>Car</option><option>Motorcycle</option><option>Bicycle</option><option>Sim Setup</option></select>
          <input className="input-futuristic" placeholder="Year" />
          <input className="input-futuristic" placeholder="Specs / Modifications" />
          <button className="btn-primary !text-xs">Add to Garage</button>
        </div>
      </div>
      <div className="grid md:grid-cols-2 gap-6">
        {vehicles.map((v) => (
          <div key={v.name} className="glass-card !p-5 flex items-start gap-4 hover:border-white/20 transition-colors group">
            <div className="w-20 h-20 rounded-xl bg-white/[0.05] flex items-center justify-center text-3xl text-white/20 border border-white/10 shrink-0">
              {v.image}
            </div>
            <div className="min-w-0 flex-1">
              <div className="flex items-center gap-2">
                <h3 className="text-base font-bold text-white">{v.name}</h3>
                <span className="px-2 py-0.5 rounded text-[9px] font-semibold uppercase bg-white/10 text-white/70 border border-white/10">{v.type}</span>
              </div>
              <p className="text-xs text-white/30 mt-1">{v.specs}</p>
              <p className="text-[10px] text-white/20 mt-2">{v.year} Model</p>
            </div>
            <button className="text-white/20 hover:text-white text-xs opacity-0 group-hover:opacity-100 transition-opacity">Edit</button>
          </div>
        ))}
      </div>
    </div>
  )
}
