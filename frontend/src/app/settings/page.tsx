'use client'

import { useState } from 'react'

const sportCategories = [
  { id: 'formula', label: 'Formula Racing', group: 'Motorsport' },
  { id: 'gt', label: 'GT Racing', group: 'Motorsport' },
  { id: 'drift', label: 'Drift', group: 'Motorsport' },
  { id: 'rally', label: 'Rally', group: 'Motorsport' },
  { id: 'drag', label: 'Drag Racing', group: 'Motorsport' },
  { id: 'motogp', label: 'MotoGP', group: 'Motorsport' },
  { id: 'endurance', label: 'Endurance Racing', group: 'Motorsport' },
  { id: 'karting', label: 'Karting', group: 'Motorsport' },
  { id: 'offroad', label: 'Off-road', group: 'Motorsport' },
  { id: 'motocross', label: 'Motocross', group: 'Motorsport' },
  { id: 'sim', label: 'Sim Racing', group: 'Motorsport' },
  { id: 'marathon', label: 'Marathon', group: 'Sports' },
  { id: 'cycling', label: 'Cycling', group: 'Sports' },
  { id: 'bmx', label: 'BMX', group: 'Sports' },
  { id: 'freestyle', label: 'Freestyle', group: 'Sports' },
  { id: 'extreme', label: 'Extreme Sports', group: 'Sports' },
  { id: 'mechanical', label: 'Mechanical Engineering', group: 'Engineering' },
  { id: 'aero', label: 'Aerodynamics', group: 'Engineering' },
  { id: 'motorsport-eng', label: 'Motorsports Engineering', group: 'Engineering' },
  { id: 'design', label: 'Vehicle Design', group: 'Engineering' },
  { id: 'cad', label: 'CAD', group: 'Engineering' },
  { id: 'simulations', label: 'Simulations', group: 'Engineering' },
]

const vehicleCategories = [
  { id: 'cars', label: 'Cars' },
  { id: 'hypercars', label: 'Hypercars' },
  { id: 'motorcycles', label: 'Motorcycles' },
  { id: 'bicycles', label: 'Bicycles' },
  { id: 'trucks', label: 'Trucks' },
  { id: 'pickups', label: 'Pickups' },
  { id: 'boats', label: 'Boats' },
  { id: 'aviation', label: 'Aviation' },
]

const parameterPresets = [
  { id: 'track', label: 'Track Day', desc: 'Optimized for circuit racing and lap times' },
  { id: 'drift', label: 'Drift', desc: 'Settings for controlled oversteer and angle' },
  { id: 'drag', label: 'Drag Racing', desc: 'Maximum acceleration and top speed' },
  { id: 'rally', label: 'Rally', desc: 'Tuned for mixed surfaces and terrain' },
  { id: 'endurance', label: 'Endurance', desc: 'Balanced for long-distance consistency' },
  { id: 'custom', label: 'Custom', desc: 'Fully manual parameter configuration' },
]

export default function SettingsPage() {
  const [accountType, setAccountType] = useState('rider')
  const [selectedSports, setSelectedSports] = useState<string[]>(['gt', 'sim', 'drift'])
  const [selectedVehicles, setSelectedVehicles] = useState<string[]>(['cars', 'hypercars', 'motorcycles'])
  const [activePreset, setActivePreset] = useState('track')

  const toggleSport = (id: string) => {
    setSelectedSports(prev => prev.includes(id) ? prev.filter(p => p !== id) : [...prev, id])
  }

  const toggleVehicle = (id: string) => {
    setSelectedVehicles(prev => prev.includes(id) ? prev.filter(p => p !== id) : [...prev, id])
  }

  const groups = [...new Set(sportCategories.map(c => c.group))]

  return (
    <div className="min-h-screen bg-black pt-24 pb-12 relative">
      <div className="cyber-grid fixed inset-0 opacity-30" />
      <div className="scanline" />
      <div className="particle-field">
        {Array.from({ length: 20 }).map((_, i) => <div key={i} className="particle" style={{ left: `${Math.random() * 100}%`, top: `${Math.random() * 100}%` }} />)}
      </div>
      <div className="max-w-5xl mx-auto px-6 relative z-10">
        <h1 className="text-4xl font-black tracking-tight mb-2"><span className="text-gradient">Settings</span></h1>
        <p className="text-white/35 mb-8">Configure your profile, categories, and performance parameters</p>

        <div className="flex gap-3 mb-8">
          {[
            { id: 'fan', label: 'Fan' },
            { id: 'rider', label: 'Rider' },
            { id: 'company', label: 'Company' },
          ].map(t => (
            <button key={t.id} onClick={() => setAccountType(t.id)}
              className={`px-6 py-2.5 rounded-lg text-xs font-bold uppercase tracking-wider transition-all ${
                accountType === t.id
                  ? 'bg-gradient-to-r from-electric-blue-400 to-blue-500 text-black shadow-[0_0_20px_rgba(0,212,255,0.2)]'
                  : 'bg-carbon-900 text-white/50 border border-white/10 hover:border-electric-blue-400/30'
              }`}>{t.label}</button>
          ))}
        </div>

        <div className="space-y-8">
          <div className="glass-card !p-8 relative">
            <div className="corner-bracket tl" /><div className="corner-bracket tr" />
            <div className="corner-bracket bl" /><div className="corner-bracket br" />
            <h2 className="text-xl font-bold text-white mb-6 flex items-center gap-3">
              <span className="w-2 h-2 rounded-full bg-electric-blue-400 shadow-[0_0_6px_rgba(0,212,255,0.5)]" />
              Profile Information
            </h2>
            <div className="grid md:grid-cols-2 gap-6">
              <div><label className="block text-xs uppercase tracking-widest text-electric-blue-400/60 mb-2">Display Name</label><input className="input-futuristic" defaultValue="Your Name" /></div>
              <div><label className="block text-xs uppercase tracking-widest text-electric-blue-400/60 mb-2">Username</label><input className="input-futuristic" defaultValue="@username" /></div>
              <div className="md:col-span-2"><label className="block text-xs uppercase tracking-widest text-electric-blue-400/60 mb-2">Bio</label><textarea className="input-futuristic min-h-[100px] resize-none" defaultValue="Professional motorsport athlete." /></div>
              <div><label className="block text-xs uppercase tracking-widest text-electric-blue-400/60 mb-2">Country</label><select className="input-futuristic"><option>Morocco</option><option>France</option><option>Japan</option><option>UK</option><option>Germany</option><option>Italy</option><option>USA</option></select></div>
              <div><label className="block text-xs uppercase tracking-widest text-electric-blue-400/60 mb-2">Account Type</label>
                <div className="input-futuristic flex items-center gap-2">
                  <span className={`px-3 py-1 rounded text-[10px] font-bold uppercase ${
                    accountType === 'rider' ? 'bg-electric-blue-400/20 text-electric-blue-400 border border-electric-blue-400/30' :
                    accountType === 'company' ? 'bg-crimson-400/20 text-crimson-400 border border-crimson-400/30' :
                    'bg-cyan-400/20 text-cyan-400 border border-cyan-400/30'
                  }`}>{accountType}</span>
                  <span className="text-white/30 text-xs">Verified · Gold Status</span>
                </div>
              </div>
            </div>
          </div>

          <div className="glass-card !p-8 relative">
            <div className="corner-bracket tl" /><div className="corner-bracket tr" />
            <div className="corner-bracket bl" /><div className="corner-bracket br" />
            <h2 className="text-xl font-bold text-white mb-6 flex items-center gap-3">
              <span className="w-2 h-2 rounded-full bg-crimson-400 shadow-[0_0_6px_rgba(255,0,64,0.5)]" />
              Sport Categories
            </h2>
            <p className="text-white/30 text-sm mb-6">Select the motorsport and sport categories you participate in or follow</p>
            {groups.map(group => (
              <div key={group} className="mb-6">
                <h3 className="text-xs uppercase tracking-widest text-white/40 mb-3 border-b border-white/5 pb-2">{group}</h3>
                <div className="flex flex-wrap gap-2">
                  {sportCategories.filter(c => c.group === group).map(cat => (
                    <button key={cat.id} onClick={() => toggleSport(cat.id)}
                      className={`px-4 py-2 rounded-lg text-xs font-semibold tracking-wider transition-all ${
                        selectedSports.includes(cat.id)
                          ? 'bg-gradient-to-r from-electric-blue-400/20 to-blue-500/20 border border-electric-blue-400/40 text-electric-blue-400 shadow-[0_0_10px_rgba(0,212,255,0.1)]'
                          : 'bg-carbon-900 border border-white/5 text-white/40 hover:border-electric-blue-400/20 hover:text-white/60'
                      }`}>{cat.label}</button>
                  ))}
                </div>
              </div>
            ))}
          </div>

          <div className="glass-card !p-8 relative">
            <div className="corner-bracket tl" /><div className="corner-bracket tr" />
            <div className="corner-bracket bl" /><div className="corner-bracket br" />
            <h2 className="text-xl font-bold text-white mb-6 flex items-center gap-3">
              <span className="w-2 h-2 rounded-full bg-cyan-400 shadow-[0_0_6px_rgba(0,255,225,0.5)]" />
              Vehicle Categories
            </h2>
            <p className="text-white/30 text-sm mb-6">Select the vehicle categories you own, race, or are interested in</p>
            <div className="flex flex-wrap gap-2">
              {vehicleCategories.map(v => (
                <button key={v.id} onClick={() => toggleVehicle(v.id)}
                  className={`px-4 py-2 rounded-lg text-xs font-semibold tracking-wider transition-all ${
                    selectedVehicles.includes(v.id)
                      ? 'bg-gradient-to-r from-cyan-400/20 to-blue-500/20 border border-cyan-400/40 text-cyan-400 shadow-[0_0_10px_rgba(0,255,225,0.1)]'
                      : 'bg-carbon-900 border border-white/5 text-white/40 hover:border-cyan-400/20 hover:text-white/60'
                  }`}>{v.label}</button>
              ))}
            </div>
          </div>

          <div className="glass-card !p-8 relative">
            <div className="corner-bracket tl" /><div className="corner-bracket tr" />
            <div className="corner-bracket bl" /><div className="corner-bracket br" />
            <h2 className="text-xl font-bold text-white mb-6 flex items-center gap-3">
              <span className="w-2 h-2 rounded-full bg-electric-blue-400 shadow-[0_0_6px_rgba(0,212,255,0.5)]" />
              Performance Parameters
            </h2>
            <p className="text-white/30 text-sm mb-6">Configure your vehicle and performance tuning presets</p>
            <div className="grid md:grid-cols-3 gap-4 mb-8">
              {parameterPresets.map(p => (
                <button key={p.id} onClick={() => setActivePreset(p.id)}
                  className={`p-4 rounded-xl text-left transition-all ${
                    activePreset === p.id
                      ? 'bg-gradient-to-br from-electric-blue-400/15 to-blue-500/10 border border-electric-blue-400/30 shadow-[0_0_15px_rgba(0,212,255,0.1)]'
                      : 'bg-carbon-900 border border-white/5 hover:border-white/20'
                  }`}>
                  <div className={`text-sm font-bold ${activePreset === p.id ? 'text-electric-blue-400' : 'text-white'}`}>{p.label}</div>
                  <div className="text-[10px] text-white/30 mt-1">{p.desc}</div>
                  {activePreset === p.id && <div className="mt-2 text-[10px] text-electric-blue-400/60">● Active</div>}
                </button>
              ))}
            </div>

            <div className="space-y-5">
              <h3 className="text-sm font-semibold text-white/80">Tuning Parameters</h3>
              {[
                { label: 'Traction Control', value: 65, color: 'blue' },
                { label: 'ABS Level', value: 40, color: 'crimson' },
                { label: 'Suspension Stiffness', value: 80, color: 'cyan' },
                { label: 'Downforce', value: 70, color: 'blue' },
                { label: 'Brake Bias (Front)', value: 55, color: 'crimson' },
                { label: 'Differential Lock', value: 60, color: 'cyan' },
              ].map(p => (
                <div key={p.label}>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-white/60">{p.label}</span>
                    <span className={p.color === 'blue' ? 'text-electric-blue-400' : p.color === 'crimson' ? 'text-crimson-400' : 'text-cyan-400'}>{p.value}%</span>
                  </div>
                  <div className="h-2 bg-carbon-900 rounded-full overflow-hidden border border-white/5">
                    <div className={`h-full rounded-full transition-all duration-500 ${
                      p.color === 'blue' ? 'progress-bar-fill' : p.color === 'crimson' ? 'progress-bar-fill-red' : 'progress-bar-fill-cyan'
                    }`} style={{ width: `${p.value}%` }} />
                  </div>
                </div>
              ))}
            </div>

            <div className="grid md:grid-cols-3 gap-4 mt-8">
              {[
                { label: 'Tire Pressure (PSI)', value: '32' },
                { label: 'Camber (Front)', value: '-2.5°' },
                { label: 'Camber (Rear)', value: '-1.8°' },
                { label: 'Toe (Front)', value: '+0.15°' },
                { label: 'Toe (Rear)', value: '+0.10°' },
                { label: 'Ride Height (mm)', value: '85' },
              ].map(p => (
                <div key={p.label} className="bg-carbon-900 rounded-lg p-3 border border-white/5">
                  <div className="text-[10px] uppercase tracking-wider text-white/40">{p.label}</div>
                  <div className="text-lg font-bold text-white mt-1">{p.value}</div>
                  <input type="range" className="w-full mt-2 accent-electric-blue-400" defaultValue={50} />
                </div>
              ))}
            </div>
          </div>

          <div className="glass-card !p-8 relative">
            <div className="corner-bracket tl" /><div className="corner-bracket tr" />
            <div className="corner-bracket bl" /><div className="corner-bracket br" />
            <h2 className="text-xl font-bold text-white mb-6 flex items-center gap-3">
              <span className="w-2 h-2 rounded-full bg-crimson-400 shadow-[0_0_6px_rgba(255,0,64,0.5)]" />
              Notification Preferences
            </h2>
            <div className="space-y-4">
              {[
                { label: 'Sponsorship Offers', desc: 'Get notified when companies send sponsorship offers' },
                { label: 'New Followers', desc: 'Alert when someone follows your profile' },
                { label: 'Messages', desc: 'New private messages from companies or riders' },
                { label: 'Live Streams', desc: 'When riders you follow go live' },
                { label: 'AI Recommendations', desc: 'Daily AI-generated content and match suggestions' },
                { label: 'Ranking Changes', desc: 'When your ranking position changes' },
              ].map(n => (
                <label key={n.label} className="flex items-center justify-between p-3 rounded-lg bg-carbon-900 border border-white/5 cursor-pointer hover:border-electric-blue-400/20 transition-colors">
                  <div>
                    <div className="text-sm font-medium text-white">{n.label}</div>
                    <div className="text-xs text-white/30">{n.desc}</div>
                  </div>
                  <div className="relative">
                    <input type="checkbox" className="sr-only peer" defaultChecked />
                    <div className="w-10 h-6 rounded-full bg-carbon-800 border border-white/10 peer-checked:bg-electric-blue-400/30 peer-checked:border-electric-blue-400/50 transition-all" />
                    <div className="absolute top-1 left-1 w-4 h-4 rounded-full bg-white/30 peer-checked:bg-electric-blue-400 peer-checked:translate-x-4 transition-all" />
                  </div>
                </label>
              ))}
            </div>
          </div>

          <div className="flex items-center gap-4 pt-4">
            <button className="btn-primary !px-10 !py-3.5 !text-sm flex items-center gap-2">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M5 13l4 4L19 7"/></svg>
              Save All Settings
            </button>
            <button className="btn-ghost !px-8 !py-3.5 !text-sm">Reset to Default</button>
            <span className="text-xs text-white/20 ml-auto">Last saved: just now</span>
          </div>
        </div>
      </div>
    </div>
  )
}
