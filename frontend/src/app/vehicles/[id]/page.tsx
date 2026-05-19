'use client'

import { useState, useEffect, useCallback, useMemo } from 'react'
import { useParams } from 'next/navigation'
import Link from 'next/link'
import { motion } from 'framer-motion'
import { getModel, listModels, listTracks, type VehicleModel, type Company, type TrackData } from '@/lib/api/vehicles'
import { computeVehicleScore, findSimilarVehicles } from '@/lib/api/recommendations'
import AIRecommendations from '@/components/vehicles/AIRecommendation'
import { Skeleton } from '@/components/ui/Skeleton'

const SPEC_GROUPS = [
  { label: 'Engine', keys: ['engine_type', 'engine_cc', 'cylinders', 'horsepower', 'torque_nm', 'fuel_type', 'battery_capacity', 'drivetrain'] },
  { label: 'Performance', keys: ['top_speed_kmh', 'zero_to_hundred', 'transmission', 'drive_type', 'weight_kg'] },
  { label: 'Classification', keys: ['category', 'subcategory', 'body_type', 'trim', 'generation', 'year_start', 'year_end'] },
  { label: 'Scores', keys: ['aero_score', 'track_score', 'reliability_score', 'safety_score'] },
]

const SPEC_LABELS: Record<string, string> = {
  engine_type: 'Engine Type', engine_cc: 'Displacement (cc)', cylinders: 'Cylinders',
  horsepower: 'Horsepower', torque_nm: 'Torque (Nm)', fuel_type: 'Fuel',
  battery_capacity: 'Battery (kWh)', drivetrain: 'Drivetrain',
  top_speed_kmh: 'Top Speed (km/h)', zero_to_hundred: '0-100 km/h (s)',
  transmission: 'Transmission', drive_type: 'Drive Type', weight_kg: 'Weight (kg)',
  category: 'Category', subcategory: 'Subcategory', body_type: 'Body Type',
  trim: 'Trim', generation: 'Generation', year_start: 'Year Start', year_end: 'Year End',
  aero_score: 'Aero Score', track_score: 'Track Score', reliability_score: 'Reliability Score', safety_score: 'Safety Score',
}

function CarSilhouette({ className, style, ...rest }: { className?: string; style?: React.CSSProperties }) {
  return (
    <svg viewBox="0 0 300 120" className={className} style={style} {...rest}>
      <rect x="20" y="35" width="260" height="50" rx="10" fill="none" stroke="currentColor" strokeWidth="1" />
      <circle cx="70" cy="90" r="18" fill="none" stroke="currentColor" strokeWidth="1" />
      <circle cx="230" cy="90" r="18" fill="none" stroke="currentColor" strokeWidth="1" />
      <path d="M50 40 L80 32 L110 40" fill="none" stroke="currentColor" strokeWidth="1" />
    </svg>
  )
}

export default function VehicleDetailPage() {
  const params = useParams()
  const [model, setModel] = useState<(VehicleModel & { company: Company }) | null>(null)
  const [related, setRelated] = useState<VehicleModel[]>([])
  const [tracks, setTracks] = useState<TrackData[]>([])
  const [loading, setLoading] = useState(true)
  const [compareList, setCompareList] = useState<string[]>([])
  const [showGallery, setShowGallery] = useState(false)
  const [galleryIdx, setGalleryIdx] = useState(0)

  useEffect(() => {
    const stored = localStorage.getItem('compare_vehicles')
    if (stored) {
      try { setCompareList(JSON.parse(stored)) } catch {}
    }
  }, [])

  useEffect(() => {
    if (!params.id) return
    setLoading(true)
    getModel(params.id as string).then(r => {
      setModel(r.data)
      const m = r.data
      if (m.category) {
        listModels({ category: m.category, page_size: 5, sort_by: 'horsepower' })
          .then(res => setRelated((res.data || []).filter(x => x.id !== m.id)))
          .catch(() => {})
      }
      if (m.company_id) {
        listTracks({ page_size: 3 }).then(res => setTracks(res.data || [])).catch(() => {})
      }
    }).catch(() => setModel(null)).finally(() => setLoading(false))
  }, [params.id])

  const toggleCompare = useCallback(() => {
    if (!model) return
    const list = [...compareList]
    if (list.includes(model.id)) {
      const updated = list.filter(id => id !== model.id)
      setCompareList(updated)
      localStorage.setItem('compare_vehicles', JSON.stringify(updated))
    } else {
      if (list.length >= 3) return
      const updated = [...list, model.id]
      setCompareList(updated)
      localStorage.setItem('compare_vehicles', JSON.stringify(updated))
    }
  }, [model, compareList])

  const galleryImages = model?.gallery_json || []

  if (loading) return (
    <div className="min-h-screen pt-20 pb-12" style={{ backgroundColor: '#090909' }}>
      <div className="max-w-[1200px] mx-auto px-6">
        <Skeleton className="h-8 w-48 mb-4" />
        <Skeleton className="h-64 w-full mb-6" />
        <div className="grid grid-cols-2 gap-4"><Skeleton className="h-24" /><Skeleton className="h-24" /><Skeleton className="h-24" /><Skeleton className="h-24" /></div>
      </div>
    </div>
  )

  if (!model) return (
    <div className="min-h-screen pt-20 pb-12 flex items-center justify-center" style={{ backgroundColor: '#090909' }}>
      <p style={{ color: '#8F8F8F' }}>Vehicle not found</p>
    </div>
  )

  return (
    <div className="min-h-screen" style={{ backgroundColor: '#090909' }}>
      <div className="max-w-[1200px] mx-auto px-4 sm:px-6 py-8">
        <div className="flex items-center gap-2 text-[10px] mb-6" style={{ color: '#8F8F8F' }}>
          <Link href="/vehicles" className="hover:text-white/60 transition-colors" style={{ color: '#8F8F8F' }}>Database</Link>
          <span>·</span>
          {model.company && (
            <Link href={`/vehicles/companies/${model.company_id}`} className="hover:text-white/60 transition-colors" style={{ color: '#8F8F8F' }}>{model.company.name}</Link>
          )}
          <span>·</span>
          <span style={{ color: '#EAEAEA' }}>{model.model_name}</span>
        </div>

        <div className="relative h-48 sm:h-64 rounded-2xl overflow-hidden mb-8 flex items-center justify-center"
          style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
        >
          <CarSilhouette className="w-2/3 h-auto opacity-10" style={{ color: 'rgba(255,255,255,0.3)' }} />
          <div className="absolute bottom-4 left-4 flex items-center gap-3">
            <div>
              <h1 className="text-2xl sm:text-3xl font-black" style={{ color: '#EAEAEA' }}>{model.model_name}{model.trim ? ` ${model.trim}` : ''}</h1>
              <p style={{ color: '#8F8F8F' }}>{model.company?.name} · {model.year_start}{model.year_end ? `–${model.year_end}` : ''}</p>
            </div>
          </div>
          {model.horsepower && (
            <div className="absolute bottom-4 right-4 px-4 py-2 rounded-xl" style={{ backgroundColor: 'rgba(0,0,0,0.6)', border: '1px solid rgba(255,255,255,0.08)' }}>
              <p className="text-2xl font-bold font-mono" style={{ color: '#EAEAEA' }}>{model.horsepower}</p>
              <p className="text-[8px] uppercase tracking-wider" style={{ color: '#8F8F8F' }}>Horsepower</p>
            </div>
          )}
          <div className="absolute top-4 right-4 px-3 py-1.5 rounded-lg" style={{ backgroundColor: 'rgba(0,0,0,0.6)', border: '1px solid rgba(255,255,255,0.08)' }}>
            <p className="text-lg font-bold font-mono" style={{ color: '#EAEAEA' }}>{computeVehicleScore(model).toFixed(0)}</p>
            <p className="text-[8px] uppercase tracking-wider" style={{ color: '#8F8F8F' }}>AI Score</p>
          </div>
        </div>

        {galleryImages.length > 0 && (
          <div className="mb-8">
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-semibold" style={{ color: '#EAEAEA' }}>Gallery</h3>
              <button
                onClick={() => setShowGallery(!showGallery)}
                className="text-[10px] font-medium transition-colors" style={{ color: '#8F8F8F' }}
              >
                {showGallery ? 'Hide' : `View all (${galleryImages.length})`}
              </button>
            </div>
            {showGallery && (
              <div className="relative rounded-2xl overflow-hidden" style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}>
                <div className="aspect-video flex items-center justify-center">
                  {typeof galleryImages[galleryIdx] === 'string' ? (
                    <img src={galleryImages[galleryIdx]} alt="" className="w-full h-full object-cover" loading="lazy" />
                  ) : (
                    <CarSilhouette className="w-1/2 h-auto opacity-20" style={{ color: 'rgba(255,255,255,0.2)' }} />
                  )}
                </div>
                <div className="flex items-center justify-between p-3">
                  <button
                    onClick={() => setGalleryIdx(i => Math.max(0, i - 1))}
                    disabled={galleryIdx === 0}
                    className="p-1.5 rounded-lg transition-all disabled:opacity-20"
                    style={{ color: '#8F8F8F' }}
                  >
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="15 18 9 12 15 6"/></svg>
                  </button>
                  <span className="text-[10px] font-mono" style={{ color: '#8F8F8F' }}>{galleryIdx + 1} / {galleryImages.length}</span>
                  <button
                    onClick={() => setGalleryIdx(i => Math.min(galleryImages.length - 1, i + 1))}
                    disabled={galleryIdx === galleryImages.length - 1}
                    className="p-1.5 rounded-lg transition-all disabled:opacity-20"
                    style={{ color: '#8F8F8F' }}
                  >
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="9 18 15 12 9 6"/></svg>
                  </button>
                </div>
              </div>
            )}
          </div>
        )}

        <div className="flex items-center gap-3 mb-6">
          <button
            onClick={toggleCompare}
            disabled={compareList.length >= 3 && !compareList.includes(model.id)}
            className="px-4 py-2 rounded-lg text-[10px] font-semibold transition-all disabled:opacity-30"
            style={{
              backgroundColor: compareList.includes(model.id) ? 'rgba(255,255,255,0.1)' : 'rgba(255,255,255,0.04)',
              color: compareList.includes(model.id) ? '#EAEAEA' : '#8F8F8F',
              border: '1px solid rgba(255,255,255,0.08)',
            }}
          >
            {compareList.includes(model.id) ? 'Remove from Compare' : 'Add to Compare'}
          </button>
          {compareList.length > 0 && (
            <Link href="/vehicles/compare"
              className="px-4 py-2 rounded-lg text-[10px] font-semibold transition-all"
              style={{ backgroundColor: '#EAEAEA', color: '#090909' }}
            >
              Compare ({compareList.length})
            </Link>
          )}
        </div>

        <div className="grid lg:grid-cols-2 gap-6 mb-8">
          {SPEC_GROUPS.map(group => {
            const specs = group.keys.filter(k => model[k as keyof typeof model] != null)
            if (specs.length === 0) return null
            return (
              <motion.div key={group.label} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
                className="p-5 rounded-2xl" style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
              >
                <h3 className="text-xs font-semibold uppercase tracking-wider mb-4" style={{ color: '#8F8F8F' }}>{group.label}</h3>
                <div className="space-y-3">
                  {specs.map(key => (
                    <div key={key} className="flex items-center justify-between">
                      <span className="text-[10px]" style={{ color: '#8F8F8F' }}>{SPEC_LABELS[key] || key}</span>
                      <span className="text-xs font-mono font-semibold" style={{ color: '#EAEAEA' }}>
                        {key === 'horsepower' && model.horsepower ? `${model.horsepower} HP` :
                         key === 'torque_nm' && model.torque_nm ? `${model.torque_nm} Nm` :
                         key === 'top_speed_kmh' && model.top_speed_kmh ? `${model.top_speed_kmh} km/h` :
                         key === 'zero_to_hundred' && model.zero_to_hundred ? `${model.zero_to_hundred}s` :
                         key === 'weight_kg' && model.weight_kg ? `${model.weight_kg} kg` :
                         key === 'engine_cc' && model.engine_cc ? `${model.engine_cc} cc` :
                         key === 'battery_capacity' && model.battery_capacity ? `${model.battery_capacity} kWh` :
                         key === 'fuel_type' ? (model.fuel_type ? model.fuel_type.charAt(0).toUpperCase() + model.fuel_type.slice(1) : '—') :
                         String(model[key as keyof typeof model] ?? '—')}
                      </span>
                    </div>
                  ))}
                </div>
              </motion.div>
            )
          })}
        </div>

        {[model.aero_score, model.track_score, model.reliability_score, model.safety_score].some(s => s != null) && (
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
            className="p-5 rounded-2xl mb-8" style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
          >
            <h3 className="text-xs font-semibold uppercase tracking-wider mb-4" style={{ color: '#8F8F8F' }}>Scores</h3>
            <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
              {[
                { label: 'Aero', value: model.aero_score },
                { label: 'Track', value: model.track_score },
                { label: 'Reliability', value: model.reliability_score },
                { label: 'Safety', value: model.safety_score },
              ].filter(s => s.value != null).map(s => (
                <div key={s.label} className="text-center">
                  <p className="text-2xl font-bold font-mono" style={{ color: '#EAEAEA' }}>{s.value}/100</p>
                  <p className="text-[9px] uppercase tracking-wider mt-1" style={{ color: '#8F8F8F' }}>{s.label}</p>
                  <div className="mt-2 h-1.5 rounded-full overflow-hidden" style={{ backgroundColor: 'rgba(255,255,255,0.06)' }}>
                    <div className="h-full rounded-full" style={{ width: `${s.value}%`, backgroundColor: '#EAEAEA' }} />
                  </div>
                </div>
              ))}
            </div>
          </motion.div>
        )}

        {tracks.length > 0 && (
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
            className="p-5 rounded-2xl mb-8" style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
          >
            <h3 className="text-xs font-semibold uppercase tracking-wider mb-4" style={{ color: '#8F8F8F' }}>Track Records</h3>
            <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {tracks.map(t => (
                <div key={t.id} className="p-3 rounded-xl" style={{ backgroundColor: 'rgba(255,255,255,0.03)' }}>
                  <p className="text-xs font-medium" style={{ color: '#EAEAEA' }}>{t.name}</p>
                  <div className="flex items-center gap-2 text-[10px] mt-0.5" style={{ color: '#8F8F8F' }}>
                    {t.country && <span>{t.country}</span>}
                    {t.length_km && <span>· {t.length_km} km</span>}
                  </div>
                  {t.lap_record && (
                    <div className="mt-2 pt-2" style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }}>
                      <span className="text-[10px] font-mono" style={{ color: '#8F8F8F' }}>Record: {t.lap_record}</span>
                      {t.record_holder && <span className="text-[10px] ml-1" style={{ color: '#8F8F8F' }}>· {t.record_holder}</span>}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </motion.div>
        )}

        {model.company && (
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
            className="p-5 rounded-2xl mb-8" style={{ backgroundColor: '#111111', border: '1px solid rgba(255,255,255,0.08)' }}
          >
            <div className="flex items-center gap-4">
              <div className="w-14 h-14 rounded-xl flex items-center justify-center text-xl font-bold shrink-0" style={{ backgroundColor: 'rgba(255,255,255,0.06)', color: '#8F8F8F' }}>
                {model.company.name?.charAt(0)}
              </div>
              <div className="min-w-0 flex-1">
                <Link href={`/vehicles/companies/${model.company_id}`} className="text-base font-semibold hover:underline" style={{ color: '#EAEAEA' }}>{model.company.name}</Link>
                <div className="flex items-center gap-3 text-[10px] mt-0.5" style={{ color: '#8F8F8F' }}>
                  {model.company.country && <span>{model.company.country}</span>}
                  {model.company.category && <span className="capitalize">{model.company.category}</span>}
                  {model.company.founded_year && <span>Founded {model.company.founded_year}</span>}
                </div>
              </div>
            </div>
          </motion.div>
        )}

        {related.length > 0 && model && (() => {
          const aiRecs = findSimilarVehicles(model, [model, ...related], 4)
          return aiRecs.length > 0 ? (
            <div className="mb-8">
              <AIRecommendations recommendations={aiRecs} />
            </div>
          ) : null
        })()}

        <div className="text-center">
          <Link href="/vehicles" className="text-[10px] transition-colors" style={{ color: '#8F8F8F' }}>← Back to Database</Link>
        </div>
      </div>
    </div>
  )
}
