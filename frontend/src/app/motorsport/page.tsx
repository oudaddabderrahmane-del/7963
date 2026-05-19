'use client'

import Link from 'next/link'

interface Category {
  id: string
  name: string
  desc: string
  icon: React.ReactNode
  color: string
  stats: { label: string; value: string }[]
  featured: boolean
}

const CATEGORIES: Category[] = [
  { id: 'formula', name: 'Formula Racing', desc: 'Open-wheel single-seater racing — the pinnacle of motorsport technology and speed.', color: '#ffffff', featured: true,
    icon: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="w-8 h-8"><path d="M5 17h14M12 7v10M7 12h10" strokeLinecap="round"/><circle cx="12" cy="12" r="10"/></svg>,
    stats: [{ label: 'Active Series', value: '8' }, { label: 'Teams', value: '42' }, { label: 'Riders', value: '128' }] },
  { id: 'gt', name: 'GT Racing', desc: 'Grand Touring endurance racing with production-based sports cars.', color: '#ffffff', featured: true,
    icon: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="w-8 h-8"><rect x="3" y="6" width="18" height="12" rx="2"/><circle cx="8" cy="14" r="2"/><circle cx="16" cy="14" r="2"/></svg>,
    stats: [{ label: 'Classes', value: '5' }, { label: 'Manufacturers', value: '12' }, { label: 'Races/Year', value: '36' }] },
  { id: 'drift', name: 'Drift', desc: 'Controlled oversteer and extreme angle driving — style meets precision.', color: '#ffffff', featured: true,
    icon: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="w-8 h-8"><path d="M21 12a9 9 0 11-9-9" strokeLinecap="round"/><path d="M12 3v9l6 3" strokeLinecap="round"/></svg>,
    stats: [{ label: 'Series', value: '6' }, { label: 'Pro Drivers', value: '85' }, { label: 'Events/Year', value: '24' }] },
  { id: 'rally', name: 'Rally', desc: 'Point-to-point racing on closed roads — the ultimate test of driver and navigator.', color: '#ffffff', featured: true,
    icon: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="w-8 h-8"><path d="M3 9l9-7 9 7v11a2 2 0 01-2 2H5a2 2 0 01-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>,
    stats: [{ label: 'Rallies', value: '58' }, { label: 'Countries', value: '32' }, { label: 'Stages', value: '1,200+' }] },
  { id: 'motogp', name: 'MotoGP', desc: 'Premium motorcycle road racing — speed, lean angles, and bravery.', color: '#ffffff', featured: false,
    icon: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="w-8 h-8"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2" strokeLinecap="round"/></svg>,
    stats: [{ label: 'Riders', value: '24' }, { label: 'Manufacturers', value: '6' }, { label: 'Races', value: '21' }] },
  { id: 'karting', name: 'Karting', desc: 'The foundation of motorsport — affordable, competitive, pure racing.', color: '#ffffff', featured: false,
    icon: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="w-8 h-8"><circle cx="12" cy="12" r="3"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4"/></svg>,
    stats: [{ label: 'Tracks', value: '850+' }, { label: 'Drivers', value: '50K+' }, { label: 'Championships', value: '120+' }] },
  { id: 'drag', name: 'Drag Racing', desc: 'Pure acceleration — the fastest 400 meters in motorsport.', color: '#ffffff', featured: false,
    icon: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="w-8 h-8"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>,
    stats: [{ label: 'Classes', value: '15+' }, { label: 'Top Speed', value: '530 km/h' }, { label: 'Records', value: '240+' }] },
  { id: 'offroad', name: 'Off-Road', desc: 'Tackling the toughest terrain — desert rallies, rock crawling, motocross.', color: '#ffffff', featured: false,
    icon: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="w-8 h-8"><path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><line x1="4" y1="22" x2="4" y2="15"/></svg>,
    stats: [{ label: 'Disciplines', value: '8' }, { label: 'Events/Year', value: '300+' }, { label: 'Countries', value: '45' }] },
  { id: 'simracing', name: 'Sim Racing', desc: 'Virtual motorsport — where digital precision meets real-world racing lines.', color: '#ffffff', featured: false,
    icon: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="w-8 h-8"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>,
    stats: [{ label: 'Platforms', value: '6' }, { label: 'Active Drivers', value: '2M+' }, { label: 'Prize Pools', value: '$5M+' }] },
  { id: 'cycling', name: 'Cycling', desc: 'Road racing, track cycling, gravel, and MTB — human-powered performance.', color: '#ffffff', featured: false,
    icon: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="w-8 h-8"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="4"/></svg>,
    stats: [{ label: 'Disciplines', value: '12' }, { label: 'Pro Teams', value: '180+' }, { label: 'Races/Year', value: '1,500+' }] },
  { id: 'freestyle', name: 'Freestyle', desc: 'FMX, skateboarding, BMX — where creativity meets extreme sport.', color: '#ffffff', featured: false,
    icon: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="w-8 h-8"><path d="M5 17h14M12 7v10M7 12h10" strokeLinecap="round"/><circle cx="12" cy="12" r="10"/></svg>,
    stats: [{ label: 'Disciplines', value: '6' }, { label: 'Events/Year', value: '45' }, { label: 'Countries', value: '28' }] },
  { id: 'marathon', name: 'Marathon', desc: 'Ultra-endurance racing — Dakar, Baja, and cross-country epics.', color: '#ffffff', featured: false,
    icon: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="w-8 h-8"><path d="M3 12h4l3-9 4 18 3-9h4"/></svg>,
    stats: [{ label: 'Events', value: '15' }, { label: 'Avg Distance', value: '5,000 km' }, { label: 'Countries', value: '20' }] },
  { id: 'aviation', name: 'Aviation', desc: 'Air racing, aerobatics, and flight performance — the sky is the limit.', color: '#ffffff', featured: false,
    icon: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="w-8 h-8"><path d="M22 2L11 13"/><path d="M22 2l-7 20-4-9-9-4 20-7z"/></svg>,
    stats: [{ label: 'Classes', value: '4' }, { label: 'Pilots', value: '120' }, { label: 'Airfields', value: '35' }] },
  { id: 'boats', name: 'Boats', desc: 'Powerboat racing, offshore, and hydroplane — motorsport on water.', color: '#ffffff', featured: false,
    icon: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="w-8 h-8"><path d="M2 12h20"/><path d="M5 12l3-6h8l3 6"/><path d="M22 12v4a2 2 0 01-2 2H4a2 2 0 01-2-2v-4"/></svg>,
    stats: [{ label: 'Series', value: '12' }, { label: 'Teams', value: '60' }, { label: 'Events/Year', value: '85' }] },
]

export default function MotorsportPage() {
  return (
    <div className="min-h-screen bg-black pt-20 pb-12">
      <div className="fixed inset-0 bg-gradient-radial from-transparent via-black/80 to-black pointer-events-none" />

      <div className="page-container relative">
        <div className="mb-12">
          <h1 className="section-title text-white">Motorsport Categories</h1>
          <p className="section-subtitle">Every discipline, every championship, every machine — unified on 7963</p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {CATEGORIES.map((cat, i) => (
            <div key={cat.id} className="glass-card group cursor-pointer animate-fade-in" style={{ animationDelay: `${i * 0.05}s` }}>
              <div className="flex items-start justify-between mb-4">
                <div className="w-12 h-12 rounded-xl flex items-center justify-center" style={{ background: 'rgba(255,255,255,0.08)', color: 'white' }}>
                  {cat.icon}
                </div>
                {cat.featured && (
                  <span className="text-[10px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded bg-white/[0.06] text-white">Featured</span>
                )}
              </div>
              <h3 className="text-lg font-bold text-white mb-2">{cat.name}</h3>
              <p className="text-sm text-white/50 leading-relaxed mb-4 line-clamp-2">{cat.desc}</p>
              <div className="grid grid-cols-3 gap-2 mb-4">
                {cat.stats.map((s) => (
                  <div key={s.label} className="text-center p-2 rounded-lg bg-white/[0.02]">
                    <p className="text-sm font-bold font-mono text-white">{s.value}</p>
                    <p className="text-[9px] text-white/30 uppercase tracking-wider mt-0.5">{s.label}</p>
                  </div>
                ))}
              </div>
              <div className="flex items-center gap-2 text-xs font-semibold text-white">
                <span>Explore {cat.name}</span>
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M5 12h14M12 5l7 7-7 7"/>
                </svg>
              </div>
              <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-gradient-to-r from-transparent via-transparent to-transparent group-hover:via-white transition-all duration-500" />
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
