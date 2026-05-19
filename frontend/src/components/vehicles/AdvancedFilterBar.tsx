'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { SlidersHorizontal, X, ChevronDown } from 'lucide-react'

export interface VehicleFilters {
  search: string
  category: string
  bodyType: string
  engineType: string
  fuelType: string
  transmission: string
  driveType: string
  hpMin: number | null
  hpMax: number | null
  yearMin: number | null
  yearMax: number | null
  sortBy: string
}

interface Props {
  filters: VehicleFilters
  onChange: (filters: VehicleFilters) => void
}

const BODY_TYPES = ['sedan', 'coupe', 'hatchback', 'wagon', 'suv', 'pickup', 'van', 'convertible', 'roadster']
const ENGINE_TYPES = ['inline', 'v', 'flat', 'rotary', 'electric', 'hybrid']
const FUEL_TYPES = ['gasoline', 'diesel', 'electric', 'hybrid', 'hydrogen', 'ethanol']
const TRANSMISSIONS = ['manual', 'automatic', 'semi-automatic', 'dsg', 'cvt', 'dct']
const DRIVE_TYPES = ['fwd', 'rwd', 'awd', '4wd']
const CATEGORIES = ['all', 'cars', 'motorcycles', 'supercars', 'hypercars', 'electric', 'trucks', 'suv', 'pickup', 'luxury', 'commercial']
const SORT_OPTIONS = [
  { value: 'model_name', label: 'Name' },
  { value: 'horsepower', label: 'Horsepower' },
  { value: 'year_start', label: 'Year' },
  { value: 'top_speed_kmh', label: 'Top Speed' },
  { value: 'torque_nm', label: 'Torque' },
  { value: 'weight_kg', label: 'Weight' },
  { value: 'zero_to_hundred', label: '0-100' },
]

export function AdvancedFilterBar({ filters, onChange }: Props) {
  const [open, setOpen] = useState(false)

  const update = (key: keyof VehicleFilters, value: any) => {
    onChange({ ...filters, [key]: value })
  }

  const clearAll = () => {
    onChange({
      search: '', category: 'all', bodyType: '', engineType: '', fuelType: '',
      transmission: '', driveType: '', hpMin: null, hpMax: null, yearMin: null, yearMax: null,
      sortBy: 'model_name',
    })
  }

  const hasActive = filters.category !== 'all' || filters.bodyType || filters.engineType ||
    filters.fuelType || filters.transmission || filters.driveType ||
    filters.hpMin || filters.hpMax || filters.yearMin || filters.yearMax

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-3">
        <div className="relative flex-1 max-w-sm">
          <input
            value={filters.search}
            onChange={e => update('search', e.target.value)}
            placeholder="Search vehicles..."
            className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-white/5 border border-white/10 text-sm text-[#EAEAEA] placeholder:text-[#6F6F6F] focus:outline-none focus:border-white/20"
          />
          <svg className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-[#6F6F6F]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
          </svg>
        </div>

        <button
          onClick={() => setOpen(!open)}
          className={`flex items-center gap-2 px-3 py-2.5 rounded-xl border text-sm transition-colors ${
            open || hasActive
              ? 'bg-white/10 border-white/20 text-[#EAEAEA]'
              : 'bg-white/5 border-white/10 text-[#8F8F8F] hover:text-[#EAEAEA]'
          }`}
        >
          <SlidersHorizontal className="w-4 h-4" />
          Filters
          {hasActive && <span className="w-2 h-2 rounded-full bg-white" />}
        </button>

        <select
          value={filters.sortBy}
          onChange={e => update('sortBy', e.target.value)}
          className="px-3 py-2.5 rounded-xl bg-white/5 border border-white/10 text-[#8F8F8F] text-sm focus:outline-none"
        >
          {SORT_OPTIONS.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
        </select>
      </div>

      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="overflow-hidden"
          >
            <div className="p-4 rounded-xl bg-white/[0.03] border border-white/[0.06] space-y-4">
              <div className="flex items-center justify-between">
                <p className="text-xs text-[#8F8F8F] font-medium uppercase tracking-wider">Advanced Filters</p>
                {hasActive && (
                  <button onClick={clearAll} className="text-xs text-[#8F8F8F] hover:text-[#EAEAEA] transition-colors">Clear all</button>
                )}
              </div>

              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div>
                  <label className="text-[11px] text-[#8F8F8F] block mb-1.5">Category</label>
                  <select
                    value={filters.category}
                    onChange={e => update('category', e.target.value)}
                    className="w-full px-3 py-2 rounded-lg bg-white/5 border border-white/10 text-[#EAEAEA] text-sm focus:outline-none"
                  >
                    {CATEGORIES.map(c => <option key={c} value={c}>{c === 'all' ? 'All' : c}</option>)}
                  </select>
                </div>

                <div>
                  <label className="text-[11px] text-[#8F8F8F] block mb-1.5">Body Type</label>
                  <select
                    value={filters.bodyType}
                    onChange={e => update('bodyType', e.target.value)}
                    className="w-full px-3 py-2 rounded-lg bg-white/5 border border-white/10 text-[#EAEAEA] text-sm focus:outline-none"
                  >
                    <option value="">Any</option>
                    {BODY_TYPES.map(t => <option key={t} value={t}>{t}</option>)}
                  </select>
                </div>

                <div>
                  <label className="text-[11px] text-[#8F8F8F] block mb-1.5">Engine</label>
                  <select
                    value={filters.engineType}
                    onChange={e => update('engineType', e.target.value)}
                    className="w-full px-3 py-2 rounded-lg bg-white/5 border border-white/10 text-[#EAEAEA] text-sm focus:outline-none"
                  >
                    <option value="">Any</option>
                    {ENGINE_TYPES.map(t => <option key={t} value={t}>{t}</option>)}
                  </select>
                </div>

                <div>
                  <label className="text-[11px] text-[#8F8F8F] block mb-1.5">Fuel</label>
                  <select
                    value={filters.fuelType}
                    onChange={e => update('fuelType', e.target.value)}
                    className="w-full px-3 py-2 rounded-lg bg-white/5 border border-white/10 text-[#EAEAEA] text-sm focus:outline-none"
                  >
                    <option value="">Any</option>
                    {FUEL_TYPES.map(t => <option key={t} value={t}>{t}</option>)}
                  </select>
                </div>

                <div>
                  <label className="text-[11px] text-[#8F8F8F] block mb-1.5">Transmission</label>
                  <select
                    value={filters.transmission}
                    onChange={e => update('transmission', e.target.value)}
                    className="w-full px-3 py-2 rounded-lg bg-white/5 border border-white/10 text-[#EAEAEA] text-sm focus:outline-none"
                  >
                    <option value="">Any</option>
                    {TRANSMISSIONS.map(t => <option key={t} value={t}>{t}</option>)}
                  </select>
                </div>

                <div>
                  <label className="text-[11px] text-[#8F8F8F] block mb-1.5">Drive</label>
                  <select
                    value={filters.driveType}
                    onChange={e => update('driveType', e.target.value)}
                    className="w-full px-3 py-2 rounded-lg bg-white/5 border border-white/10 text-[#EAEAEA] text-sm focus:outline-none"
                  >
                    <option value="">Any</option>
                    {DRIVE_TYPES.map(t => <option key={t} value={t}>{t}</option>)}
                  </select>
                </div>

                <div>
                  <label className="text-[11px] text-[#8F8F8F] block mb-1.5">HP Range</label>
                  <div className="flex items-center gap-2">
                    <input value={filters.hpMin || ''} onChange={e => update('hpMin', e.target.value ? Number(e.target.value) : null)} placeholder="Min" type="number" className="w-full px-2 py-2 rounded-lg bg-white/5 border border-white/10 text-[#EAEAEA] text-sm placeholder:text-[#6F6F6F] focus:outline-none" />
                    <span className="text-[#6F6F6F]">—</span>
                    <input value={filters.hpMax || ''} onChange={e => update('hpMax', e.target.value ? Number(e.target.value) : null)} placeholder="Max" type="number" className="w-full px-2 py-2 rounded-lg bg-white/5 border border-white/10 text-[#EAEAEA] text-sm placeholder:text-[#6F6F6F] focus:outline-none" />
                  </div>
                </div>

                <div>
                  <label className="text-[11px] text-[#8F8F8F] block mb-1.5">Year Range</label>
                  <div className="flex items-center gap-2">
                    <input value={filters.yearMin || ''} onChange={e => update('yearMin', e.target.value ? Number(e.target.value) : null)} placeholder="From" type="number" className="w-full px-2 py-2 rounded-lg bg-white/5 border border-white/10 text-[#EAEAEA] text-sm placeholder:text-[#6F6F6F] focus:outline-none" />
                    <span className="text-[#6F6F6F]">—</span>
                    <input value={filters.yearMax || ''} onChange={e => update('yearMax', e.target.value ? Number(e.target.value) : null)} placeholder="To" type="number" className="w-full px-2 py-2 rounded-lg bg-white/5 border border-white/10 text-[#EAEAEA] text-sm placeholder:text-[#6F6F6F] focus:outline-none" />
                  </div>
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
