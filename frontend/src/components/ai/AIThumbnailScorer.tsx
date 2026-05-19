'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { useAIStore } from '@/stores/aiStore'

export default function AIThumbnailScorer() {
  const { thumbnailScore, analyzeThumbnail } = useAIStore()
  const [url, setUrl] = useState('')

  const handleAnalyze = () => {
    if (!url) return
    analyzeThumbnail(url)
  }

  return (
    <div className="bg-[#111111] border border-white/10 rounded-2xl p-5">
      <div className="flex items-center gap-2 mb-4">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#8F8F8F" strokeWidth="1.5">
          <rect x="3" y="3" width="18" height="18" rx="2" />
          <circle cx="8.5" cy="8.5" r="1.5" />
          <polyline points="21 15 16 10 5 21" />
        </svg>
        <span className="text-sm font-medium text-[#EAEAEA]">Thumbnail Scorer</span>
      </div>

      <div className="flex gap-2 mb-4">
        <input
          type="text"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          placeholder="Thumbnail image URL..."
          className="flex-1 px-3 py-2 bg-black border border-white/10 rounded-lg text-xs text-[#EAEAEA] focus:outline-none focus:border-white/20"
        />
        <button
          onClick={handleAnalyze}
          disabled={!url}
          className="px-4 py-2 rounded-lg bg-white text-black text-xs font-semibold disabled:opacity-30 hover:opacity-90 transition-opacity"
        >
          Score
        </button>
      </div>

      {thumbnailScore && (
        <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="space-y-3">
          <div className="flex items-center gap-3">
            <div className="flex-1 h-2 bg-black rounded-full overflow-hidden">
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${thumbnailScore.score}%` }}
                transition={{ duration: 0.5 }}
                className="h-full bg-white/30 rounded-full"
              />
            </div>
            <span className="text-lg font-bold font-mono text-[#EAEAEA]">{thumbnailScore.score}/100</span>
          </div>

          {thumbnailScore.elements.length > 0 && (
            <div className="space-y-1.5">
              {thumbnailScore.elements.map((el) => (
                <div key={el.name} className="flex items-center justify-between py-1">
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-[#8F8F8F]">{el.name}</span>
                    <span className="text-[9px] text-[#8F8F8F]/60">{el.reason}</span>
                  </div>
                  <div className="flex items-center gap-1">
                    <div className="w-12 h-1 bg-black rounded-full overflow-hidden">
                      <div className="h-full bg-white/20 rounded-full" style={{ width: `${el.score}%` }} />
                    </div>
                    <span className="text-[9px] font-mono text-[#8F8F8F]">{el.score}</span>
                  </div>
                </div>
              ))}
            </div>
          )}

          {thumbnailScore.suggestions.length > 0 && (
            <div className="pt-2 border-t border-white/5">
              <p className="text-[9px] text-[#8F8F8F] uppercase tracking-wider mb-1">Suggestions</p>
              <ul className="space-y-0.5">
                {thumbnailScore.suggestions.map((s, i) => (
                  <li key={i} className="text-[10px] text-[#8F8F8F]/70 flex items-start gap-1">
                    <span className="w-1 h-1 rounded-full bg-white/20 mt-1.5 shrink-0" />
                    {s}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </motion.div>
      )}

      {!thumbnailScore && (
        <p className="text-xs text-[#8F8F8F] text-center py-6">Enter a thumbnail URL to get an AI score</p>
      )}
    </div>
  )
}
