'use client'

import { useState } from 'react'

export default function ImportPage() {
  const [type, setType] = useState('vehicles')
  const [format, setFormat] = useState('csv')

  return (
    <div className="min-h-screen bg-black pt-24 pb-12 relative">
      <div className="grain-overlay" />
      <div className="max-w-4xl mx-auto px-6">
        <h1 className="text-4xl font-black text-white tracking-tight mb-2">Big Data Import</h1>
        <p className="text-white/35 mb-8">Bulk import vehicles, telemetry, tracks, brands, and more</p>

        <div className="glass-card !p-6 mb-6">
          <div className="flex flex-wrap gap-3 mb-6">
            {['vehicles', 'motorcycles', 'tracks', 'telemetry', 'brands', 'championships', 'products', 'rider-data'].map((t) => (
              <button key={t} onClick={() => setType(t)}
                className={`px-4 py-2 rounded-lg text-xs uppercase tracking-wider transition-all ${
                  type === t ? 'bg-white text-black font-semibold' : 'bg-white/5 text-white/50 hover:bg-white/10'
                }`}>{t.replace('-', ' ')}</button>
            ))}
          </div>
          <div className="flex gap-3 mb-6">
            {['csv', 'json', 'sql', 'pickle'].map((f) => (
              <button key={f} onClick={() => setFormat(f)}
                className={`px-4 py-2 rounded-lg text-xs uppercase tracking-wider transition-all ${
                  format === f ? 'bg-white text-black font-semibold' : 'bg-white/5 text-white/50 hover:bg-white/10'
                }`}>{f.toUpperCase()}</button>
            ))}
          </div>
          <div className="border-2 border-dashed border-white/10 rounded-xl p-12 text-center hover:border-white/30 transition-colors cursor-pointer">
            <svg className="w-12 h-12 mx-auto mb-4 text-white/20" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4 16v2a2 2 0 002 2h12a2 2 0 002-2v-2M7 10l5 5 5-5M12 15V3" />
            </svg>
            <p className="text-white/40 text-sm">Drop your {format.toUpperCase()} file here or click to browse</p>
            <p className="text-white/20 text-xs mt-2">Supports up to 500MB — Auto-validates and indexes</p>
          </div>
          <div className="mt-6 p-4 rounded-lg bg-white/[0.03] border border-white/10">
            <h3 className="text-sm font-semibold text-white mb-2">Import Summary</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-center">
              {[
                { label: 'Records', value: '0' },
                { label: 'Valid', value: '0' },
                { label: 'Errors', value: '0' },
                { label: 'Processing', value: 'Idle' },
              ].map((s) => (
                <div key={s.label}>
                  <div className="text-lg font-bold text-white">{s.value}</div>
                  <div className="text-[10px] text-white/30 uppercase tracking-wider">{s.label}</div>
                </div>
              ))}
            </div>
          </div>
          <div className="flex gap-3 mt-6">
            <button className="btn-primary !px-8 !py-3 !text-sm">Start Import</button>
            <button className="btn-ghost !px-6 !py-3 !text-sm">Validate Only</button>
          </div>
        </div>

        <div className="glass-card !p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Supported Import Types</h3>
          <div className="grid md:grid-cols-3 gap-4 text-xs">
            {[
              { type: 'Vehicles', formats: 'CSV, JSON, SQL, Pickle', desc: 'Car models, specs, brands, years' },
              { type: 'Motorcycles', formats: 'CSV, JSON, SQL', desc: 'Motorcycle models, specs, brands' },
              { type: 'Telemetry', formats: 'CSV, JSON', desc: 'Lap data, speed, braking, throttle' },
              { type: 'Tracks', formats: 'CSV, JSON, Pickle', desc: 'Track layouts, sectors, maps' },
              { type: 'Brands', formats: 'CSV, JSON', desc: 'Manufacturers, logos, categories' },
              { type: 'Championships', formats: 'CSV, JSON, SQL', desc: 'Series, seasons, results, standings' },
            ].map((item) => (
              <div key={item.type} className="p-4 rounded-lg bg-white/[0.03] border border-white/5">
                <h4 className="font-bold text-white mb-1">{item.type}</h4>
                <p className="text-white/30 mb-1">{item.formats}</p>
                <p className="text-white/20">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
