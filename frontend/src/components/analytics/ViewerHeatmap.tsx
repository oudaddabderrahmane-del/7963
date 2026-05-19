'use client'

import type { HeatmapEntry } from '@/lib/api/analytics'

interface ViewerHeatmapProps {
  data: HeatmapEntry[]
}

const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

export default function ViewerHeatmap({ data }: ViewerHeatmapProps) {
  if (data.length === 0) return null

  const maxIntensity = Math.max(...data.map((d) => d.intensity), 1)

  const grid: (HeatmapEntry | null)[][] = DAYS.map((_, dayIdx) => {
    return Array.from({ length: 24 }, (_, hour) => {
      return data.find((d) => d.day_of_week === dayIdx && d.hour === hour) || null
    })
  })

  return (
    <div>
      <div className="flex gap-1">
        <div className="w-8 shrink-0" />
        <div className="flex-1 flex gap-0.5">
          {Array.from({ length: 24 }, (_, i) => (
            <div key={i} className="flex-1 text-[7px] text-[#8F8F8F] text-center">{i}h</div>
          ))}
        </div>
      </div>
      {grid.map((row, dayIdx) => (
        <div key={dayIdx} className="flex gap-1 items-center mt-0.5">
          <div className="w-8 shrink-0 text-[9px] text-[#8F8F8F]">{DAYS[dayIdx]}</div>
          <div className="flex-1 flex gap-0.5">
            {row.map((entry, hour) => {
              const intensity = entry ? (entry.intensity / maxIntensity) : 0
              return (
                <div
                  key={hour}
                  className="flex-1 aspect-square rounded-sm group relative"
                  style={{
                    backgroundColor: intensity > 0
                      ? `rgba(255, 255, 255, ${0.04 + intensity * 0.2})`
                      : 'rgba(255,255,255,0.02)',
                  }}
                >
                  {entry && (
                    <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-1 bg-[#EAEAEA] text-black text-[8px] px-1.5 py-0.5 rounded whitespace-nowrap opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none z-10">
                      {entry.views.toLocaleString()} views
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        </div>
      ))}
    </div>
  )
}
