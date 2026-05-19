'use client'

const vehicles = [
  { name: 'BMW M4 CSL', brand: 'BMW', year: 2024, type: 'Car', hp: 550 },
  { name: 'Ducati Panigale V4', brand: 'Ducati', year: 2024, type: 'Motorcycle', hp: 214 },
  { name: 'Porsche 911 GT3 RS', brand: 'Porsche', year: 2023, type: 'Car', hp: 518 },
]

export default function SavedVehiclesPage() {
  return (
    <div className="space-y-8 max-w-5xl">
      <h1 className="text-3xl font-black text-white tracking-tight">Saved Vehicles</h1>
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
        {vehicles.map((v) => (
          <div key={v.name} className="glass-card !p-5 hover:border-white/20 transition-colors group">
            <div className="w-full h-32 rounded-xl bg-white/[0.03] flex items-center justify-center text-4xl text-white/10 border border-white/5 mb-4">⬡</div>
            <h3 className="text-base font-bold text-white">{v.name}</h3>
            <div className="flex items-center gap-2 text-xs text-white/40 mt-1">
              <span>{v.brand}</span>
              <span>{v.year}</span>
              <span>{v.hp}hp</span>
            </div>
            <span className="inline-block mt-2 px-2 py-0.5 rounded text-[9px] font-semibold uppercase bg-white/10 text-white/70">{v.type}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
