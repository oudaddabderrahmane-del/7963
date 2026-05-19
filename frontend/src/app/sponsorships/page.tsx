'use client'

import { useState } from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'

const SPONSORSHIP_LISTINGS = [
  { id: '1', company: 'Red Bull Racing', budget: '$50k–$100k', category: 'Energy Drink', looking: 'Sim racers, content creators', type: 'Ongoing' },
  { id: '2', company: 'Pirelli', budget: '$20k–$50k', category: 'Tires', looking: 'Track day drivers, reviewers', type: 'Seasonal' },
  { id: '3', company: 'Shell Helix', budget: '$10k–$30k', category: 'Lubricants', looking: 'Mechanics, educators', type: 'Project' },
  { id: '4', company: 'Recaro', budget: '$5k–$15k', category: 'Seats', looking: 'Racing teams, builders', type: 'Ongoing' },
  { id: '5', company: 'Akrapovič', budget: '$10k–$25k', category: 'Exhaust', looking: 'Motorcycle influencers', type: 'Ongoing' },
  { id: '6', company: 'Brembo', budget: '$15k–$40k', category: 'Brakes', looking: 'Track reviewers, engineers', type: 'Project' },
]

export default function SponsorshipsPage() {
  const [search, setSearch] = useState('')
  const [type, setType] = useState('all')

  const filtered = SPONSORSHIP_LISTINGS.filter(s => {
    if (type !== 'all' && s.type.toLowerCase() !== type) return false
    if (search && !s.company.toLowerCase().includes(search.toLowerCase()) && !s.category.toLowerCase().includes(search.toLowerCase())) return false
    return true
  })

  return (
    <div className="min-h-screen" style={{ backgroundColor: '#090909' }}>
      <div className="max-w-[1200px] mx-auto px-4 py-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-xl font-bold" style={{ color: '#EAEAEA' }}>Sponsorship Marketplace</h1>
            <p className="text-xs mt-1" style={{ color: '#8F8F8F' }}>Connect brands with creators. Powered by 7963.</p>
          </div>
        </div>

        <div className="flex flex-wrap gap-3 mb-6">
          <input value={search} onChange={e => setSearch(e.target.value)}
            className="flex-1 min-w-[200px] px-4 py-2.5 rounded-xl text-sm outline-none"
            style={{ backgroundColor: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)', color: '#EAEAEA' }}
            placeholder="Search companies, categories..."
          />
          <div className="flex gap-2">
            {['all', 'ongoing', 'seasonal', 'project'].map(t => (
              <button key={t} onClick={() => setType(t)}
                className={`px-3 py-2 rounded-lg text-[10px] font-semibold uppercase tracking-wider transition-all ${
                  type === t ? 'text-white' : 'text-white/40'
                }`}
                style={{
                  backgroundColor: type === t ? 'rgba(255,255,255,0.08)' : 'rgba(255,255,255,0.03)',
                  border: `1px solid ${type === t ? 'rgba(255,255,255,0.15)' : 'rgba(255,255,255,0.04)'}`,
                }}
              >
                {t}
              </button>
            ))}
          </div>
        </div>

        {filtered.length === 0 ? (
          <div className="text-center py-16">
            <p className="text-sm" style={{ color: '#8F8F8F' }}>No sponsorship opportunities match your criteria</p>
          </div>
        ) : (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
            {filtered.map((s, i) => (
              <motion.div
                key={s.id}
                initial={{ opacity: 0, y: 15 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.05 }}
                className="p-5 rounded-2xl transition-all"
                style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
              >
                <div className="flex items-center justify-between mb-3">
                  <h3 className="text-sm font-semibold" style={{ color: '#EAEAEA' }}>{s.company}</h3>
                  <span className="text-[9px] px-2 py-0.5 rounded font-semibold uppercase tracking-wider"
                    style={{ backgroundColor: 'rgba(255,255,255,0.06)', color: '#8F8F8F' }}
                  >
                    {s.type}
                  </span>
                </div>
                <p className="text-[10px] mb-1" style={{ color: '#8F8F8F' }}>{s.category}</p>
                <p className="text-xs font-medium mb-2" style={{ color: '#EAEAEA' }}>Looking for: {s.looking}</p>
                <div className="flex items-center justify-between mt-3 pt-3" style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }}>
                  <span className="text-[10px] font-mono font-semibold" style={{ color: '#8F8F8F' }}>{s.budget}</span>
                  <button className="px-4 py-1.5 rounded-lg text-[9px] font-semibold transition-all"
                    style={{ backgroundColor: 'rgba(255,255,255,0.06)', color: '#EAEAEA' }}
                    onMouseEnter={e => { e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.1)' }}
                    onMouseLeave={e => { e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.06)' }}
                  >
                    Apply
                  </button>
                </div>
              </motion.div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
